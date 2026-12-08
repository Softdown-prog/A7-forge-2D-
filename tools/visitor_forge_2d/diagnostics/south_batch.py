"""Run isolated, bounded reference diagnostics against captured Terrania creatures."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

EXPECTED = (
    'mire-hydra','dune-scorpion','solar-scarab','rotten-marsh-ent','poison-scout-toad',
    'carrion-sandworm','sand-beetle','dune-rat','sand-goblin','desert-orc','clay-troll',
    'dune-scout','oasis-elf','mirage-imp','horned-viper','carrion-vulture','cactus-sprout',
)


def write(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False)+'\n', encoding='utf-8')


def one(source, output, kind):
    import resource
    from visitor_forge_2d.reference_extract import extract
    from visitor_forge_2d.reference_detail import pack, unpack
    from visitor_forge_2d.reference_shape import analyze
    from visitor_forge_2d.reference_topology import analyze as topology_analyze
    from visitor_forge_2d.reference_regions import analyze as regions_analyze
    from visitor_forge_2d.reference_region_tracks import analyze as region_tracks_analyze
    from visitor_forge_2d.reference_region_appearance import analyze as region_appearance_analyze
    from visitor_forge_2d.reference_temporal import analyze as temporal_analyze
    from visitor_forge_2d.reference_appearance import pack as appearance_pack, unpack_appearance

    started = time.monotonic()
    image = source / (kind+'.png')
    layout = json.loads((source/(kind+'.layout.json')).read_text(encoding='utf-8'))
    stage = 'extract'
    try:
        report = extract(image, layout, output)
        stage = 'detail'
        detail = pack(output)
        masks = unpack(detail)
        write(output/'detail.json', detail)
        stage = 'shape'
        shapes = analyze(report)
        write(output/'shape.json', shapes)
        stage = 'topology'
        topology = topology_analyze(output, report)
        write(output/'topology.json', topology)
        if any(not f['skeleton'] for f in topology['frames']):
            raise ValueError('Empty adaptive skeleton')
        stage = 'regions'
        regions = regions_analyze(output, report, topology)
        write(output/'regions.json', regions)
        stage = 'region_tracks'
        tracks = region_tracks_analyze(regions, aligned=True)
        write(output/'region-tracks.json', tracks)
        stage = 'region_appearance'
        region_appearance = region_appearance_analyze(image, output, report, regions, aligned=True)
        write(output/'region-appearance.json', region_appearance)
        stage = 'temporal'
        temporal = temporal_analyze(output, report, baseline_actions=('idle','walk'),
                                    target_action='attack', aligned=True, source=image)
        write(output/'temporal.json', temporal)
        stage = 'appearance'
        appearance = appearance_pack(image, report, detail)
        colors = unpack_appearance(appearance, detail)
        write(output/'appearance.json', appearance)
        stage = 'quality'
        empty = [f"{a}:{i}" for (a,i), m in masks.items() if not m]
        if len(masks) != 12 or len(colors) != len(masks) or empty:
            raise ValueError(f'Invalid frame coverage: {len(masks)} masks; empty={empty}')
        result = {'status':'pass','frames':len(masks),'sourceSha256':report['sourceSha256'],
                  'maskSha256':detail['maskSha256'],
                  'foregroundPixels':[f['pixels'] for f in report['frames']],
                  'skeletonEndpoints':[len(f['endpoints']) for f in shapes['frames']],
                  'adaptiveEndpoints':[len(f['endpoints']) for f in topology['frames']],
                  'adaptiveSkeletonCells':[len(f['skeleton']) for f in topology['frames']],
                  'mainTerminalCandidates':[len(f['components'][0]['terminalCandidates']) for f in regions['frames']],
                  'coreCandidates':[sum(len(c['coreCandidates']) for c in f['components']) for f in regions['frames']],
                  'detachedComponents':[len(f['components'])-1 for f in regions['frames']],
                  'regionMatchedTransitions':tracks['matchedTransitions'],
                  'regionEligiblePreviousCandidates':tracks['eligiblePreviousCandidates'],
                  'regionTracksStarted':tracks['tracksStarted'],
                  'regionAppearanceRecoveredCandidates':region_appearance['recoveredCandidates'],
                  'regionAppearanceMissingDescriptors':region_appearance['missingDescriptors'],
                  'temporalAttackFrames':len(temporal['frames']),
                  'temporalNovelRegions':sum(len(f['regions']) for f in temporal['frames']),
                  'temporalDetachedNovelRegions':sum(r['kind']=='detached-novel' for f in temporal['frames'] for r in f['regions']),
                  'effectReviewPriority':sum(r['colorEvidence']['reviewHint']=='priority-effect-review' for f in temporal['frames'] for r in f['regions']),
                  'colorNovelReview':sum(r['colorEvidence']['reviewHint']=='color-novel-review' for f in temporal['frames'] for r in f['regions']),
                  'ambiguousNovelRegions':sum(r['colorEvidence']['reviewHint']=='ambiguous' for f in temporal['frames'] for r in f['regions'])}
    except Exception as error:
        result = {'status':'failed','stage':stage,'error':f'{type(error).__name__}: {error}'[:1000]}
    usage = resource.getrusage(resource.RUSAGE_SELF)
    result.update(elapsedSeconds=round(time.monotonic()-started,3),
                  cpuSeconds=round(usage.ru_utime+usage.ru_stime,3),
                  peakRssKiB=usage.ru_maxrss)
    print(json.dumps(result,allow_nan=False))


def batch(source, output, timeout):
    if output.exists():
        raise ValueError('Use a new output directory')
    output.mkdir(parents=True)
    captures = json.loads((source/'capture.json').read_text(encoding='utf-8'))
    if tuple(captures['expected']) != EXPECTED:
        raise ValueError('Unexpected capture manifest')
    by_id = {r['id']:r for r in captures['results']}
    records = []
    started = time.monotonic()
    for kind in EXPECTED:
        capture = by_id.get(kind, {'status':'failed','error':'Capture result missing'})
        if capture['status'] != 'captured':
            result = {'status':'failed','stage':'capture','error':capture.get('error','Unknown capture error')}
        else:
            try:
                proc = subprocess.run([sys.executable, str(Path(__file__).resolve()),
                                       str(source), str(output/kind), '--one', kind],
                                      capture_output=True,text=True,timeout=timeout)
                if proc.returncode:
                    raise RuntimeError((proc.stderr or proc.stdout)[-1000:])
                result = json.loads(proc.stdout)
                if capture.get('edgeFrames') or capture.get('blankFrames'):
                    result.update(status='failed',stage='capture_quality',
                                  error='Clipped or empty source frame')
            except subprocess.TimeoutExpired:
                result = {'status':'failed','stage':'timeout','error':f'Exceeded {timeout}s'}
            except Exception as error:
                result = {'status':'failed','stage':'worker','error':str(error)[:1000]}
        records.append({'id':kind,'capture':capture,**result})
        write(output/'batch-report.json',{'contract':'A7_SOUTH_DIAGNOSTIC_V1',
              'expected':len(EXPECTED),'completed':len(records),
              'passed':sum(r['status']=='pass' for r in records),
              'failed':sum(r['status']!='pass' for r in records),
              'elapsedSeconds':round(time.monotonic()-started,3),
              'rigInferred':False,'artApproved':False,'results':records})
    return int(any(r['status']!='pass' for r in records))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--timeout', type=int, default=90)
    parser.add_argument('--one', choices=EXPECTED)
    args = parser.parse_args()
    if args.one:
        one(args.source,args.output,args.one)
    else:
        if not 1 <= args.timeout <= 300:
            parser.error('Timeout must be 1..300 seconds')
        raise SystemExit(batch(args.source,args.output,args.timeout))
