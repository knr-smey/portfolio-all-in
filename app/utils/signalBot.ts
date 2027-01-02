// Settings of the chart's Telegram bots: shape and checks for the dashboard.
// Laravel checks again with the same rules (backend-laravel/app/Http/Requests/SignalBotRequest.php).

export const BOT_TIMEFRAMES = ['1m', '2m', '3m', '5m', '15m', '30m', '1h', '4h', '1d'] as const
export const BOT_MAX_SIGNALS = 20

export const PAPER_EXITS: Record<string, string> = {
  fixed: 'Original SL / TP',
  structure: 'Dynamic SL / TP',
  breakeven: 'Break even',
  partial: 'Partial TP',
  trailing: 'Trailing stop',
  combined: 'Dynamic + partial + protected trail',
}

export const ICT_FILTERS = {
  trend: '15m / 1h / 4h trend · 20',
  sweep: 'Liquidity sweep · 15',
  block: 'Order block · 10',
  gap: 'FVG retest · 15',
  volume: 'Volume · 10',
  adx: 'ADX · 5',
}

export interface SignalBotSettings {
  signalOnly: boolean
  enabled: boolean
  /** Always empty when it comes from the server. Empty when saving = keep the saved one. */
  token: string
  chatId: string
  /** Topic of a group, empty = none */
  topicId: string
  strategy: 'ema' | 'fvg' | 'both' | 'ict'
  ict: { exit: string; mode: 'paper' | 'telegram'; score: number; filters: string[] }
  timeframe: (typeof BOT_TIMEFRAMES)[number]
  language: 'km' | 'en'
  /** New signals a day (0 means unlimited); results and status messages don't count */
  dailyLimit: number
  /** Stop for the day after losing this many R, empty = no limit */
  dailyLossLimit: number | null | ''
  btcProfile: 'generic' | 'standard' | 'cent'
  btcSpread: number | null | ''
  accountBalance: number
  riskPercent: number
  sendExits: boolean
  sendStatus: boolean
}

export interface SignalBot extends Omit<SignalBotSettings, 'token'> {
  market: 'BTCUSD' | 'XAUUSD'
  /** Last 4 characters of the saved token, or null */
  tokenEnd: string | null
  ictStatus?: { time: number; timeframe: string; mode: string; label: string; summary: string } | null
  sentToday: number
  /** Net result of the signals that closed today, in R */
  todayR: number
  /** The bot service looked at these settings in the last 5 minutes */
  running: boolean
  error: string | null
}

export interface BotResults {
  totals: { strategy: SignalBotSettings['strategy']; timeframe: string; count: number; wins: number; net: number; usd: number | null }[]
  /** Newest first */
  latest: { strategy: SignalBotSettings['strategy']; timeframe: string; side: string | null; time: number; open: boolean; result: string | null; net: number | null; usd: number | null }[]
}

export type SignalBotErrors = Partial<Record<keyof SignalBotSettings, string>>

export const botSettings = (bot: SignalBot): SignalBotSettings => ({
  signalOnly: bot.signalOnly ?? false,
  btcProfile: bot.btcProfile ?? 'generic', btcSpread: bot.btcSpread ?? null,
  enabled: bot.enabled, token: '', chatId: bot.chatId, topicId: bot.topicId, timeframe: bot.timeframe, language: bot.language,
  accountBalance: bot.accountBalance ?? 10000, riskPercent: bot.riskPercent ?? 1,
  ict: { exit: bot.ict?.exit ?? 'fixed', mode: bot.ict?.mode ?? 'paper', score: bot.ict?.score ?? 80, filters: [...(bot.ict?.filters ?? Object.keys(ICT_FILTERS))] },
  strategy: bot.strategy ?? 'ema', dailyLimit: bot.dailyLimit, dailyLossLimit: bot.dailyLossLimit ?? null, sendExits: bot.sendExits, sendStatus: bot.sendStatus,
})

export function validateSignalBot(settings: SignalBotSettings, hasToken: boolean): SignalBotErrors {
  const errors: SignalBotErrors = {}
  if (settings.token && !/^\d{6,12}:[\w-]{30,60}$/.test(settings.token)) errors.token = 'This doesn’t look like a bot token. Copy it again from @BotFather.'
  if (settings.chatId && !/^(-?\d{4,20}|@\w{5,32})$/.test(settings.chatId)) errors.chatId = 'Use a number like -1001234567890, or a name like @mychannel.'
  // 1 is the General topic: Telegram only accepts that one without a number
  if (settings.topicId && !/^([2-9]|[1-9]\d{1,8})$/.test(settings.topicId)) errors.topicId = 'Use the topic’s number, like 42. For the General topic, leave this empty.'
  const valid = (value: number, max: number) =>
    Number.isFinite(value) && value >= 0.01 && value <= max && Number(value.toFixed(2)) === value
  if (!valid(settings.accountBalance, 999999999999.99)) errors.accountBalance = 'Enter a positive USD balance with up to two decimal places.'
  if (!valid(settings.riskPercent, 100)) errors.riskPercent = 'Enter 0.01–100% with up to two decimal places.'
  if (!Number.isInteger(settings.dailyLimit) || settings.dailyLimit < 0 || settings.dailyLimit > BOT_MAX_SIGNALS) {
    errors.dailyLimit = `Choose Unlimited or a number from 1 to ${BOT_MAX_SIGNALS}.`
  }
  const loss = settings.dailyLossLimit
  if (loss !== null && loss !== '' && !(loss >= 0.5 && loss <= 50 && Number(loss.toFixed(2)) === loss)) {
    errors.dailyLossLimit = 'Choose 0.5 to 50, or leave it empty for no limit.'
  }
  const spread = settings.btcSpread
  if (settings.btcProfile !== 'generic' && spread !== null && spread !== ''
    && (!(spread > 0 && spread <= 99999999) || Number(spread.toFixed(4)) !== spread)) {
    errors.btcSpread = 'Enter Ask minus Bid in USD, up to four decimal places.'
  }
  if (settings.strategy === 'ict') {
    if (!Number.isInteger(settings.ict.score) || settings.ict.score < 1 || settings.ict.score > 100) errors.ict = 'Choose a score from 1 to 100.'
    if (settings.ict.mode === 'paper') return errors
  }
  if (settings.enabled && !settings.token && !hasToken) errors.token = 'Add the bot token before you turn this on.'
  if (settings.enabled && !settings.chatId) errors.chatId = 'Add the chat before you turn this on.'
  return errors
}
