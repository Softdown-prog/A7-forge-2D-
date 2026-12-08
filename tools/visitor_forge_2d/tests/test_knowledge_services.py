import io
import pytest

from visitor_forge_2d import knowledge_services as svc


class Exists(Exception):
    response={"ResponseMetadata":{"HTTPStatusCode":412}}


class R2:
    def __init__(self):
        self.objects={}
    def put_object(self,**kw):
        assert kw["IfNoneMatch"]=="*"
        key=(kw["Bucket"],kw["Key"])
        if key in self.objects:
            raise Exists()
        self.objects[key]=kw["Body"]
    def get_object(self,Bucket,Key):
        data=self.objects[(Bucket,Key)]
        return {"ContentLength":len(data),"Body":io.BytesIO(data)}


class DB:
    def __init__(self):
        self.rows={}
    def cursor(self):
        return self
    def __enter__(self):
        return self
    def __exit__(self,*args):
        pass
    def execute(self,sql,params):
        if sql.lstrip().startswith("INSERT"):
            self.rows.setdefault(params[:4],params[4:])
        else:
            self.current=self.rows.get(params)
    def fetchone(self):
        return self.current


def test_r2_configuration():
    env={"A7_R2_ENDPOINT":"https://"+"a"*32+".r2.cloudflarestorage.com",
         "A7_R2_ACCESS_KEY_ID":"test","A7_R2_SECRET_ACCESS_KEY":"test"}
    assert svc.r2_config(env)[1]=="a7-forge-knowledge"
    for endpoint in ("http://example.org","https://evil.r2.cloudflarestorage.com.example.org",
                     "https://"+ "a"*32+".r2.cloudflarestorage.com/path"):
        with pytest.raises(ValueError):
            svc.r2_config({**env,"A7_R2_ENDPOINT":endpoint})
    with pytest.raises(ValueError):
        svc.r2_config({})


def test_roundtrip_dedup_and_source_links(tmp_path):
    conn,client=DB(),R2()
    bucket="a7-forge-knowledge"
    source=tmp_path/"source.png"
    source.write_bytes(b"original image")
    first=svc.put(conn,client,bucket,"terrania",None,"original",source)
    again=svc.put(conn,client,bucket,"terrania",None,"original",source)
    assert first["created"] and not again["created"]
    assert len(client.objects)==len(conn.rows)==1
    mask=tmp_path/"mask.png"
    mask.write_bytes(b"mask bytes")
    derived=svc.put(conn,client,bucket,"terrania",first["sourceSha256"],"mask",mask)
    out=tmp_path/"output.png"
    args=(conn,client,bucket,"terrania",first["sourceSha256"],"mask",derived["objectSha256"])
    assert svc.get(*args,out)["verified"]
    assert out.read_bytes()==mask.read_bytes()
    with pytest.raises(FileExistsError):
        svc.get(*args,out)
    with pytest.raises(ValueError):
        svc.get(conn,client,bucket,"other",first["sourceSha256"],"mask",derived["objectSha256"],tmp_path/"other")
    client.objects[(bucket,derived["objectKey"])]=b"bad content"
    with pytest.raises(ValueError):
        svc.get(*args,tmp_path/"corrupt")
    assert not (tmp_path/"corrupt").exists()


def test_existing_corrupt_content_not_overwritten():
    client=R2()
    data=b"right"
    key=svc.object_key("terrania",svc.sha256(data))
    client.objects[("bucket",key)]=b"wrong"
    with pytest.raises(ValueError):
        svc.upload(client,"bucket",key,data)
    assert client.objects[("bucket",key)]==b"wrong"


def test_validation_and_size_limit(tmp_path,monkeypatch):
    with pytest.raises(ValueError):
        svc.object_key("../escape","a"*64)
    with pytest.raises(ValueError):
        svc.validate("terrania","a"*64,"original","b"*64)
    monkeypatch.setattr(svc,"MAX_BYTES",4)
    path=tmp_path/"large"
    path.write_bytes(b"12345")
    with pytest.raises(ValueError):
        svc.read_file(path)
    with pytest.raises(ValueError):
        svc.put(DB(),R2(),"bucket","terrania",None,"mask",path)


def test_registry_conflict():
    conn=DB()
    svc.register(conn,"terrania","a"*64,"mask","b"*64,12,"bucket-one")
    with pytest.raises(ValueError):
        svc.register(conn,"terrania","a"*64,"mask","b"*64,12,"bucket-two")


class Missing(Exception):
    response={"ResponseMetadata":{"HTTPStatusCode":404}}


class ProbeR2(R2):
    def delete_object(self,Bucket,Key):
        assert Key.startswith("v1/probes/")
        self.objects.pop((Bucket,Key),None)
    def head_object(self,Bucket,Key):
        if (Bucket,Key) not in self.objects:
            raise Missing()
        return {}


@pytest.mark.parametrize("fail", [False,True])
def test_smoke_rolls_back_and_removes_probe(monkeypatch,fail):
    conn,client=DB(),ProbeR2()
    rollback=[]
    conn.rollback=lambda: (conn.rows.clear(),rollback.append(True))
    monkeypatch.setattr(svc,"check_db",lambda conn: {"dimensions":256})
    monkeypatch.setattr(svc.semantic,"store",lambda conn,payload:"revision")
    monkeypatch.setattr(svc.semantic,"search_db",
                        lambda *args: [] if fail else [{"revision":"revision"}])
    # Existing real object must remain untouched.
    client.objects[("bucket","v1/terrania/sha256/aa/"+"a"*64)]=b"existing"
    if fail:
        with pytest.raises(ValueError):
            svc.smoke(conn,client,"bucket")
    else:
        assert svc.smoke(conn,client,"bucket")["probeCleanupVerified"]
    assert rollback==[True] and conn.rows=={}
    assert len(client.objects)==1 and list(client.objects.values())==[b"existing"]
