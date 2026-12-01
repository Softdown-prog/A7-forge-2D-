export type CustomerStage = "arriving" | "waiting" | "to_pc" | "sitting" | "using" | "standing" | "shopping" | "leaving";
export type Costume = "regular" | "female" | "female-bob" | "female-ponytail" | "clown" | "vampire" | "stitched-monster" | "rabbit" | "mouse-mascot";
export type Item = "soda" | "candy" | "snacks";
/** Preferência leve, fixa por visita; saves antigos não têm esse campo. */
export type CustomerPreference = "economy" | "comfort" | "gaming" | "quick";

/** Direções de mundo são dado de simulação, não dependem do renderizador. */
export type ActorDirection = "north" | "south" | "east" | "west";
export interface Point { x: number; y: number }

export interface Customer {
  id: number;
  x: number; y: number;
  stage: CustomerStage;
  /** Última orientação do deslocamento; persiste quando o cliente para. */
  facing?: ActorDirection;
  target: Point;
  /** Lugar atual na fila física; opcional para partidas anteriores. */
  queueIndex?: number;
  retailQueueItem?: Item;
  retailQueueIndex?: number;
  /** Limita buscas de desvio; salvo para conservar retomadas de partidas. */
  nextCrowdRetryMinute?: number;
  /** Minutos consecutivos sem progresso; limitado e compatível com saves legados. */
  stalledMinutes?: number;
  /** Incoming visitor waits off the doorstep while departing visitors pass. */
  doorwayYielding?: boolean;
  /** Waypoints seguintes ao target, serializáveis e opcionais para saves anteriores. */
  route?: Point[];
  /** Minutos de transição sentando/levantando. */
  poseMinutes?: number;
  wantsSnack?: boolean;
  needs?: {thirst:number;hunger:number;energy:number};
  /** Dinheiro pessoal fictício do visitante; não é o caixa do estabelecimento. */
  wallet?: number;
  /** Novas visitas usam o saldo pessoal ao contratar; saves anteriores preservam o comportamento. */
  budgetAware?: boolean;
  /** Student of the local Linux forum: only wants a real Linux PC. */
  linuxEnthusiast?:boolean;
  /** Perfil determinístico calculado na entrada; não depende do RNG da simulação. */
  preference?: CustomerPreference;
  desiredItem?: Item | null;
  desiredProduct?: import("./merchandise.js").ProductId;
  /** No máximo uma bebida e um alimento por visita, inclusive após importar save. */
  retailConsumption?: {product:import("./merchandise.js").ProductId;untilMinute:number};
  purchasedDrink?: boolean;
  purchasedFood?: boolean;
  /** Pedido de cópias já avaliado no balcão; impede reprocessamento após recarga. */
  discCopyChecked?: boolean;
  /** Pedido de impressão já avaliado no balcão; não repetir após salvar. */
  printChecked?: boolean;
  /** Atendimento exclusivo de impressão, sem sessão, reserva ou desgaste de PC. */
  serviceRequest?: "printing" | "disc-copy";
  costume: Costume;
  /** Cliente VIP (opcional para saves antigos). */
  vip?: boolean;
  /** Prefere títulos 2005+; derivado do ID, sem sorteio adicional. */
  gpuGamer?: boolean;
  /** Jogo avançado desejado ao entrar; opcional para saves antigos.
   * Não é compra nem garante vaga/licença/execução. */
  preferredGpuGame?: import("./gpuGames.js").GpuGameId;
  /** Sessão cobrada com adicional de jogo GPU; preservado em saves. */
  gpuGameCharged?: boolean;
  /** Identifica uma turma de amigos em rede; compatível com saves antigos. */
  multiplayerVisitId?: number;
  /** Participante do corujão real: ID do dia de sexta, separado da visita diurna. */
  nightMeetupDay?: number;
  /** Estação prometida enquanto este amigo espera no caixa. */
  multiplayerAssignedPc?: number;
  /** Estação PS1 reservada ao pagar; independente do PC e da internet. */
  ps1StationIndex?: number;
  /** 0 = original; 1 = cadeira adicional. Saves antigos assumem 0. */
  ps1SeatIndex?: 0|1;
  ps2StationIndex?: number;
  ps2SeatIndex?: 0|1;
  /** Contract rate captured at checkout, unaffected by later price changes. */
  consolePaidHourly?: number;
  pcIndex: number | null;
  usedMinutes: number;
  /** Duração contratada na chegada; saves antigos usam 45 minutos. */
  sessionMinutes?: number;
  waitingMinutes: number;
  offlineWait: number;
  happy: boolean;
}
export interface StationAccount {
 sessions:number;vipSessions:number;sessionRevenue:number;vipRevenue:number;
 occupiedMinutes:number;energyShare:number;
}
/** Histórico acumulado, sem custos de peças, aluguel e compras de estoque. */
export interface Inventory { soda: number; candy: number; snacks: number }
export interface GameState {
  version: 1;
  totalMinutes: number;
  leftoverMinutes: number;
  rng: number;
  cash: number;
  revenue: number;
  expenses: number;
  /** Energia acumulada desde a última cobrança mensal (R$ fracionários). */
  energyAccrued?: number;
  /** Contratos mensais, diárias de atendimento pendentes e último dia de serviço remunerado. */
  employees?:{cleaner?:boolean;technician?:boolean};
  employeePayrollAccrued?:number;
  employeeLastAccruedDay?:{cleaner?:number;technician?:number};
  /** Dias de atendimento contratual neste ciclo de 30 dias (ausente em saves antigos). */
  employeeWorkedDays?:{cleaner?:number;technician?:number};
  /** Minutos-PC utilizados e disponíveis no mês atual: acumuladores de uso real. */
  monthPcUsedMinutes?: number;
  monthPcCapacityMinutes?: number;
  lastMonthPcUsedMinutes?: number;
  lastMonthPcCapacityMinutes?: number;
  /** Base de receita/despesa no início do mês para não contar dinheiro duas vezes. */
  monthRevenueBase?: number;
  monthExpensesBase?: number;
  lastMonthRevenue?: number;
  lastMonthExpenses?: number;
  /** Última conta mensal paga, com as cinco parcelas e data do fechamento.
   * Ausente em saves de versões anteriores. */
  lastPaidMonthlyBill?: import("./financialClarity.js").PaidMonthlyBill;
  bank?: import("./bankLoan.js").BankAccount;
  /** Métricas opcionais; saves antigos começam a coletar após carregar. */
  stationLedger?: StationAccount[];
  reputation: number;
  /** Histórico curto de avaliações reais; ausente em saves antigos. */
  customerFeedback?: import("./customerFeedback.js").CustomerFeedback[];
  /** 2 = modelo de preços histórico; ausência = save clássico. */
  economyVersion?:2;
  pricePerHour: number;
  /** Próximo atendimento disponível no balcão, em minutos de jogo. */
  counterBusyUntil?: number;
  /** Preços por produto, opcionais para saves antigos. */
  retailPrices?: Record<Item,number>;
  /** Serviço abstrato do balcão, sem objeto ou posição no mapa. */
  discCopier?: import("./discCopy.js").DiscCopier;
  /** Impressão de documentos no balcão; sem ocupar um PC. */
  printer?: import("./printService.js").PrinterService;
  /** Tony studies Linux after the March 1999 forum email. */
  linuxResearchStartedDay?:number;
  /** Paid six-issue magazine series from the March 1999 forum referral. */
  linuxMagazineSubscriptionDay?:number;
  linuxMagazineIssuesReceived?:number;
  linuxMagazineLastDeliveryDay?:number;
  /** Assinatura Top Games: opcional para saves legados; cobrança apenas ao receber a revista. */
  /** New historical saves discover console titles through magazines; absent in pre-feature saves. */
  topGamesUnlockMode?:"magazines";
  topGamesSubscriptionDay?:number;
  topGamesSubscriptionActive?:boolean;
  topGamesReceivedIssues?:string[];
  topGamesLastDeliveryDay?:number;
  /** Visiting postman delivering the next paid printed magazine. */
  postmanDelivery?:import("./postmanDelivery.js").PostmanDelivery;
  linuxMailSeenIds?:import("./linuxQuest.js").LinuxMailId[];
  /** Boot selection is independent of retained Windows licenses. */
  pcLinuxInstalled?:boolean[];
  pcOperatingSystems?:import("./linuxQuest.js").PcOperatingSystem[];
  /** Physical Linux-ready models bought as distinct stations in the shop. */
  pcLinuxModels?:(import("./linuxMachines.js").LinuxMachineId|null)[];
  linuxSessions?:number;
  linuxRevenue?:number;
  /** Nível de hardware por PC, 1 é o computador original. */
  pcTiers?: number[];
  /** Desligamento por estação, ausente em saves antigos = ligado. */
  pcPoweredOff?: boolean[];
  /** Peças por estação; null/ausente usa a configuração CRT legada do nível. */
  pcComponents?: Array<import("./hardwareCatalog.js").PcComponents|null>;
  /** GPU por computador; ausente em saves anteriores. */
  pcGpus?: Array<import("./gpuCatalog.js").GpuId|null>;
  pcLcdModels?: Array<"lcd05"|"lcd08"|"lcd12"|"lcd17"|"lcd24"|null>;
  /** Contrato de atacado opcional para saves antigos: 1 padrão, 2 parceiro. */
  supplierTier?: 1 | 2;
  merchandise?: import("./merchandise.js").MerchandiseState;
  /** Dia da última campanha; compatível com saves antigos. */
  promotionDay?: number;
  /** Versão do Windows por estação, independente do upgrade de hardware. */
  pcWindows?: Array<"win98"|"win2000"|"winxp"|"winvista"|"win7"|"win8"|"win10"|"win11">;
  /** Licenças pagas por PC; saves anteriores mantêm o Windows 98 preinstalado. */
  pcWindowsLicenses?: boolean[];
  windowsInstallJobs?: import("./windowsInstallation.js").WindowsInstallJob[];
  internetTier: number;
  offlineUntil: number;
  licensedGames: boolean;
  /** Estações físicas compradas em 2002+: TV CRT, console, bancada e uma cadeira. */
  ps1Stations?: Array<import("./ps1.js").Ps1Station>;
  /** Cópias físicas compradas na loja, sem licenças e sem custo recorrente. */
  ps1Discs?: Partial<Record<import("./ps1.js").Ps1DiscId,number>>;
  ps1HourlyPrice?:number;
  ps1Sessions?:number;
  ps1Revenue?:number;
  ps2Stations?: Array<import("./ps2.js").Ps2Station>;
  ps2Games?: Partial<Record<import("./ps2.js").Ps2GameId,number>>;
  ps2HourlyPrice?:number;
  ps2Sessions?:number;
  ps2Revenue?:number;
  /** Títulos individuais de 1998/1999, ausentes em saves antigos. */
  licensedEraGames?: import("./eraGames.js").EraGameId[];
  /** Licenças avançadas por estabelecimento (opcional em saves antigos). */
  licensedGpuGames?: import("./gpuGames.js").GpuGameId[];
  /** Instalações por PC; sem este campo, saves antigos mantêm todos os jogos licenciados instalados. */
  gpuGameInstalls?: import("./gpuGames.js").GpuGameId[][];
  /** Downloads de software por PC; ausente nos saves anteriores. */
  gpuGameInstallJobs?: import("./gpuGames.js").GpuGameInstallJob[];
  /** Procura e atendimento medidos por jogo; opcional em saves antigos. */
  gpuGameDemand?: import("./gpuDemand.js").GpuGameDemand;
  expansionLevel: number;
  installedPcs?: number;
  /** Extensões de terreno independentes; ausentes em saves anteriores. */
  roomExtensions?: { west:number; east:number; south:number; north?:number };
  /** Segmentos de parede construídos no grid. */
  interiorWalls?: Array<{axis:"x"|"y";x:number;y:number}>;
  /** Portas internas em segmentos da grade, distintas de paredes sólidas. */
  interiorDoors?: Array<{axis:"x"|"y";x:number;y:number}>;
  /** Posições das estações adicionais nas alas ampliadas. */
  annexPcs?: Array<{slotId:string}>;
  furniture?: {poster:number;plant:number;table:number};
  furniturePlacements?: Array<{kind:"poster"|"plant"|"table";slotId:string;rotation?:0|1|2|3}>;
  /** Edição física gratuita; IDs das estações preservam peças, licenças e receita. */
  objectPlacements?: Array<{id:string;x:number;y:number;rotation:0|1|2|3}>;
  /** Pôsteres originais retirados pelo jogador; índices estáveis de 0 a 6. */
  removedBuiltPosters?: number[];
  /** Desgaste percentual por estação; saves antigos iniciam em zero. */
  pcWear?: number[];
  repairJobs?: import("./services.js").RepairJob[];
  binFill?: number[];
  /** Lixo derramado quando as lixeiras atingem a capacidade total. */
  overflowWaste?: number;
  cleaningJob?: import("./services.js").CleaningJob;
  inventory: Inventory;
  customers: Customer[];
  nextCustomerId: number;
  served: number;
  /** Eventos visuais transitórios de pagamento, drenados a cada frame. */
  paymentEffects?: Array<{amount:number;x:number;y:number}>;
  lostCustomers: number;
  purchases: number;
  /** Eventos de venda para que o áudio use a mercadoria correta, não um contador genérico. */
  saleEffects?: Array<{item:Item;amount?:number;x?:number;y?:number}>;
  /** Impressão paga: evento de áudio efêmero, sem persistência. */
  printEffects?: Array<{customerId:number}>;
  /** Efeitos transitórios de início de digitação, disparados apenas ao começar a usar o PC. */
  keyboardEffects?: Array<{customerId:number;pcIndex:number}>;
  /** Falas temporárias; não afetam economia, descartadas pela UI. */
  speechEffects?: Array<{text:string;x:number;y:number;kind:"complaint"|"praise"}>;
  weather: "sun" | "rain";
  eventLog: string[];
  notices?: import("./notices.js").GameNotice[];
  /** Turma física durante o expediente; rodada inicia após todos se sentarem. */
  multiplayerVisit?: {
    id:number;size:2|3;memberIds:number[];createdMinute:number;paid?:boolean;
    sessionMinutes?:30|45;startedMinute?:number;
  };
  multiplayerLastVisitDay?: number;
  /** Número de rodadas de rede iniciadas com clientes reais, opcional em saves antigos. */
  multiplayerRoundsPlayed?: number;
  /** Somente um RASCUNHO de planejamento; não reserva PCs nem executa turnos. */
  fridayMeetupDraft?: {fridayDay:number;seats:2|3;status:"draft"|"confirmed";format?:"free"|"tournament"|"knockout"};
  /** Relógio civil independente: a sexta fica congelada no último minuto até sábado 10h. */
  nightMeetup?: {
    fridayDay:number;seats:2|3;elapsed:number;phase:"arriving"|"playing"|"leaving"|"closed";
    pcIndexes:number[];memberIds:number[];paidIds:number[];startedAt?:number;
    revenue:number;retailRevenue:number;
    /** Torneio opcional: pontuação derivada de minutos realmente jogados nos PCs. */
    tournament?: import("./nightTournament.js").NightTournamentState;
  };
  lastNightMeetup?: {fridayDay:number;seats:number;paid:number;playedMinutes:number;revenue:number;retailRevenue:number;
    tournament?: import("./nightTournament.js").NightTournamentResult;
  };
  /** Galeria da lan house: só finais eliminatórias concluídas geram troféus. */
  nightTournamentTrophies?: import("./nightKnockout.js").NightKnockoutTrophy[];
  lastDecisionDay?: number;
  /** Semente exclusiva do calendário de cartas; não avança RNG de visitantes. */
  mailScheduleSeed?: number;
  /** Ponto de partida da distribuição, preservado ao migrar partidas anteriores. */
  mailStartDay?: number;
  /** Cartas já entregues; permanecem únicas mesmo após compactar o correio. */
  mailSeenIds?: import("./mailCalendar.js").SporadicMailId[];
  /** Carta histórica única do Bug do Milênio, também após compactar o correio. */
  y2kNoticeDelivered?: boolean;
  /** Anos de lançamentos PS2 notificados, únicos mesmo após limpar a caixa. */
  ps2ReleaseMailSeenYears?: import("./ps2ReleaseMail.js").Ps2ReleaseMailYear[];
  /** Eric: carta pessoal de 2000 entregue, mesmo após compactação do correio. */
  ericFirstMailDelivered?: boolean;
  /** Carta pessoal do primo Eric em meados de 2000; registro persistente. */
  ericSecondMailDelivered?: boolean;
  /** Histórias únicas: sorteadas uma única vez, mesmo após compactar o envelope. */
  storySeenIds?: import("./storyEvents.js").StoryId[];
  /** Cadeias persistentes: retorno e encerramento independentes do RNG. */
  storyRecords?: import("./storyEvents.js").StoryRecord[];
  /** Bônus/penalidades temporários que afetam clientes realmente chegando. */
  storyVisitorEffects?: import("./storyEvents.js").StoryVisitorEffect[];
  /** Não permite sortear uma segunda vistoria elétrica na mesma partida. */
  electricalInspectionSeen?: boolean;
  /** Adequação da instalação concluída por profissional. */
  electricalWiringRegularized?: boolean;
  /** Dia limite contado a partir do pedido de prazo, não é data fixa de evento. */
  electricalDeadlineDay?: number;
  /** A prorrogação é única e opcional. */
  electricalExtensionUsed?: boolean;
  /** Autuação única, sem multas diárias repetidas. */
  electricalInspectionFineApplied?: boolean;
  contentFilterInstalled?: boolean;
  windowsNoticeFine?: boolean;
  copyrightNoticeFine?: boolean;
}
export interface Result { ok: boolean; message: string }
export const SESSION_MINUTES = 45;
export const DAY_MINUTES = 720;
/** Última admissão às 20h30 (abertura às 10h); fechamento às 22h. */
export const LAST_ADMISSION_MINUTE = DAY_MINUTES - 90;
export const OPEN_HOUR = 10;
export const GAME_SAVE_KEY = "lhs-save-v1";
