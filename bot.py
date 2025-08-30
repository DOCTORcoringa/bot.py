import readline from 'readline'
import makeWASocket from '@whiskeysockets/baileys'
import { useMultiFileAuthState } from '@whiskeysockets/baileys'
import P from 'pino'

const arabic = "ا ب ت ث ج ح خ د ذ ر ز س ش ص ض ط ظ ع غ ف ق ك ل م ن ه و ي آ أ ؤ إ ئ ء ة ى ّ ْ ً ٍ ٌ َ ُ ِ ّ ٰ "
const hebrew = "א ב ג ד ה ו ז ח ט י כ ל מ נ ס ע פ צ ק ר ש ת ך ם ן ף ץ "
const geez = "ሀ ሁ ሂ ሃ ሄ ህ ሆ ለ ሉ ሊ ላ ሌ ል ሎ ሏ ሐ ሑ ሒ ሓ ሔ ሕ ሖ ሗ መ ሙ ሚ ማ ሜ ም ሞ "
const baseText = arabic + hebrew + geez

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
})

function question(query) {
  return new Promise(resolve => rl.question(query, resolve))
}

async function sendLongMessage(sock, jid, text) {
  const maxChunk = 4000
  for(let i = 0; i < text.length; i += maxChunk) {
    const part = text.substring(i, i + maxChunk)
    await sock.sendMessage(jid, { text: part })
    await new Promise(r => setTimeout(r, 750))
  }
}

async function start() {
  const { state, saveCreds } = await useMultiFileAuthState('./auth_info')
  const sock = makeWASocket({
    auth: state,
    printQRInTerminal: true,
    logger: P({ level: 'silent' }),
  })

  sock.ev.on('creds.update', saveCreds)
  sock.ev.on('connection.update', ({ connection, lastDisconnect, qr }) => {
    if (qr) console.log('Escaneie o QR code no WhatsApp')
    if (connection === 'close') {
      console.log('Conexão fechada:', lastDisconnect?.error)
      process.exit(0)
    }
    if (connection === 'open') console.log('Conectado ao WhatsApp!')
  })

  await new Promise(r => setTimeout(r, 10000))

  const numeroRaw = await question('Digite número destino (ex: 5511999999999): ')
  const numero = numeroRaw.trim() + '@s.whatsapp.net'

  const quantidadeRaw = await question('Quantidade total de caracteres para enviar (max 65000): ')
  let quantidade = parseInt(quantidadeRaw.trim())
  if (isNaN(quantidade) || quantidade < 1) {
    console.log('Quantidade inválida, usando 50000 por padrão.')
    quantidade = 50000
  }
  if (quantidade > 65000) {
    console.log('Quantidade acima do limite, ajustando para 65000.')
    quantidade = 65000
  }

  // Criar texto com os alfabetos repetidos até alcançar o tamanho solicitado
  let message = baseText.repeat(Math.ceil(quantidade / baseText.length)).slice(0, quantidade)

  console.log(`Enviando mensagem com ${quantidade} caracteres para ${numero}...`)

  await sendLongMessage(sock, numero, message)
  console.log('Envio finalizado!')

  rl.close()
}

start().catch(console.error)
