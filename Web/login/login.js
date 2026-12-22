// The login window of the game on itch.io. itch.io serves every game from one
// address, so another game there could read a password typed into ours. It is
// typed here instead, on our own site, and goes only to our game server, which
// then logs in the game that opened this window. Nothing goes back to that page.
'use strict';
const GAMES = ['https://html-classic.itch.zone', 'https://html.itch.zone'];
const AT_HOME = location.hostname === '127.0.0.1';
const HOST = AT_HOME ? '127.0.0.1' : 'api.hellfeather.net';
const forms = {};
for (const name of ['login', 'register', 'ask', 'reset', 'confirm']) forms[name] = document.querySelector('#' + name);
const said = document.querySelector('#said');
// QuaxelAccountResultCode: Ok, that no game waits with this code, that an
// emailed code is on its way, that the new password is set, and that a new
// account waits for its emailed code.
const OK = 0;
const NOT_WAITING = 18;
const CODE_SENT = 19;
const WRONG_CODE = 20;
const TOO_MANY_ATTEMPTS = 12;
const PASSWORD_CHANGED = 23;
const CONFIRM_EMAIL = 25;
let game = null;

function say(text, kind = '') {
    said.textContent = text;
    said.className = kind;
}

function show(which) {
    for (const name in forms) {
        forms[name].hidden = name !== which;
        document.querySelector('#show-' + name)?.classList.toggle('on', name === which);
    }
    Array.from(forms[which].querySelectorAll('input')).find(input => !input.value)?.focus();
}

function enable(on) {
    for (const form of Object.values(forms)) form.querySelector('button:not(.link)').disabled = !on;
}

// The first code from the page that opened this one, if it is the game's.
function hear(event) {
    if (game || event.source !== window.opener || !event.source) return;
    if (!GAMES.includes(event.origin) && !(AT_HOME && event.origin.startsWith('http://127.0.0.1:'))) return;
    const parts = /^(\d{1,5}) ([0-9a-f]{64}) (login|register) ([0-9a-f]{64})?$/.exec(event.data?.quaxelMessage);
    if (!parts || !(AT_HOME || parts[1] === '7779' || parts[1] === '7780')) return;
    game = {port: parts[1], code: parts[2], certificate: AT_HOME ? parts[4] : null};
    say('');
    enable(true);
    show(parts[3]);
}

const bytes = hex => Uint8Array.from(hex.match(/../g), pair => parseInt(pair, 16));

// QuaxelAccountCodec's fields: a length byte and ASCII. Anything else becomes
// a 0 byte, which the server's rules refuse.
function field(text) {
    const codes = Array.from(text, letter => letter.charCodeAt(0) < 128 && letter.length === 1 ? letter.charCodeAt(0) : 0);
    return [codes.length, ...codes];
}

function message(form) {
    const value = name => form.elements[name].value;
    if (form === forms.login) return [2, ...field(value('name').trim()), ...field(value('password')), 0];
    if (form === forms.ask) return [6, ...field(value('name').trim())];
    if (form === forms.confirm) return [10, ...field(value('email')), ...field(value('code').replace(/[\s-]/g, '').toUpperCase())];
    if (form === forms.reset) return [7, ...field(value('name').trim()), ...field(value('code').replace(/[\s-]/g, '').toUpperCase()),
        ...field(value('password')), ...field(value('again'))];
    return [1, form.elements.terms.checked ? 1 : 0, ...field(value('email').trim()), ...field(value('name').trim()),
        ...field(value('password')), ...field(value('again')), 0];
}

// Sends a form and gives [code, words]. Datagrams can get lost: it is repeated
// until the server answers, which counts it once.
async function send(form) {
    const packet = new Uint8Array([1, ...bytes(game.code), ...message(form)]);
    const options = game.certificate ? {serverCertificateHashes: [{algorithm: 'sha-256', value: bytes(game.certificate)}]} : {};
    const link = new WebTransport(`https://${HOST}:${game.port}/login`, options);
    link.closed.catch(() => {});
    let repeat = 0;
    let late = 0;
    try {
        const slow = new Promise((_, failed) => { late = setTimeout(() => failed(new Error('no answer')), 20000); });
        await Promise.race([link.ready, slow]);
        const writer = link.datagrams.writable.getWriter();
        const push = () => writer.write(packet).catch(() => {});
        push();
        repeat = setInterval(push, 700);
        const {value} = await Promise.race([link.datagrams.readable.getReader().read(), slow]);
        if (!value || value[0] !== 1) throw new Error('no answer');
        return [value[1], new TextDecoder().decode(value.subarray(2))];
    } finally {
        clearInterval(repeat);
        clearTimeout(late);
        packet.fill(0);
        try { link.close(); } catch { /* never opened */ }
    }
}

async function submit(event) {
    event.preventDefault();
    const form = event.target;
    if (!game || form.querySelector('button:not(.link)').disabled) return;
    enable(false);
    say('Please wait...');
    try {
        let [code, words] = await send(form);
        // A quick login can overtake the game's own message about the code.
        for (let tries = 0; code === NOT_WAITING && tries < 3; tries++) {
            await new Promise(done => setTimeout(done, 1000));
            [code, words] = await send(form);
        }
        if (code === CODE_SENT || code === PASSWORD_CHANGED) {
            const name = form.elements.name.value;
            for (const input of form.querySelectorAll('input')) input.value = '';
            const next = code === CODE_SENT ? 'reset' : 'login';
            forms[next].elements.name.value = name;
            enable(true);
            show(next);
            say(words, 'good');
            return;
        }
        if (code === CONFIRM_EMAIL) {
            forms.confirm.elements.email.value = form.elements.email.value.trim();
            forms.confirm.elements.code.value = '';
            for (const name of ['password', 'again']) form.elements[name].value = '';
            enable(true);
            show('confirm');
            say(words, 'good');
            return;
        }
        if (code !== OK) {
            // The code can't help any more: back to the registration.
            if (form === forms.confirm && code !== WRONG_CODE && code !== TOO_MANY_ATTEMPTS) show('register');
            say(words, 'bad');
            enable(true);
            return;
        }
        for (const input of form.querySelectorAll('input')) input.value = '';
        say("You're logged in. Go back to the game.", 'good');
        setTimeout(() => window.close(), 1500);
    } catch {
        say("Couldn't reach the server. Your network may block it (UDP).", 'bad');
        enable(true);
    }
}

for (const name in forms) {
    forms[name].addEventListener('submit', submit);
    document.querySelector('#show-' + name)?.addEventListener('click', () => {
        say('');
        if (name === 'ask') forms.ask.elements.name.value = forms.login.elements.name.value;
        show(name);
    });
}
enable(false);
if (!window.opener) {
    say('Open this window from the game: choose Online Play, then Log in.', 'bad');
} else if (!window.WebTransport) {
    say('This browser is too old for online play. Please use a newer Chrome or Edge.', 'bad');
} else {
    say('Waiting for the game...');
    addEventListener('message', hear);
    window.opener.postMessage('quaxel-window-ready', '*');
}
