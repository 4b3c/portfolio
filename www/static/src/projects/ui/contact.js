// The contact form: the cabin's mailbox, and the same form again at the bottom
// of the list, for people who'd rather not walk. You can't walk while the
// mailbox is open, so typing in it doesn't move you.
import { state } from '../state.js';
import { track, visitorId } from '../visits.js';

const contact = document.getElementById('contact');
const contactForm = contact.querySelector('[data-form]');
const contactSent = contact.querySelector('[data-sent]');
const contactStatus = contact.querySelector('[data-status]');
export function openContact() {
  contact.style.display = '';          // not `hidden`: its Tailwind `flex` class would override that
  state.contactOpen = true;
  contactForm.hidden = false;
  contactSent.hidden = true;
  contactStatus.hidden = true;
  contactForm.querySelector('input').focus();
}
function closeContact() {
  contact.style.display = 'none';
  state.contactOpen = false;
  document.activeElement?.blur();      // so the arrow keys go back to walking
}
contact.querySelectorAll('[data-close]').forEach((b) => b.addEventListener('click', closeContact));
contact.addEventListener('click', (e) => { if (e.target === contact) closeContact(); });
window.addEventListener('keydown', (e) => { if (state.contactOpen && e.code === 'Escape') closeContact(); });

// Cloudflare Turnstile: its script loads, and each form's widget is drawn, the
// first time someone starts typing in that form, so walking the forest never
// waits on Cloudflare. The widget puts its token in the form as
// cf-turnstile-response, which /contact checks. A token works once, so the
// widget is reset after every send.
const siteKey = contact.dataset.turnstileKey;
let turnstileLoaded;
function loadTurnstile() {
  turnstileLoaded ??= new Promise((resolve, reject) => {
    window.onTurnstileLoad = () => resolve(window.turnstile);
    const script = document.createElement('script');
    script.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=onTurnstileLoad';
    script.async = true;
    script.onerror = () => { turnstileLoaded = null; reject(); };
    document.head.appendChild(script);
  });
  return turnstileLoaded;
}
function checker(form) {
  let started = false;
  let widget = null;                   // Turnstile's id for this form's widget, once drawn
  form.addEventListener('focusin', () => {
    if (started || !siteKey) return;
    started = true;
    loadTurnstile().then((turnstile) => {
      widget = turnstile.render(form.querySelector('[data-turnstile]'),
        { sitekey: siteKey, theme: 'light', size: 'flexible' });
    }).catch(() => { started = false; });   // try again next time they type
  });
  return () => { if (widget !== null) window.turnstile.reset(widget); };
}

// Sends a form ([data-form] in `box`) to /contact with fetch, so the page
// stays put, then swaps it for its [data-sent] thank-you. `where` says which
// form it was, in the visit notes (visits.js).
function wire(box, where, onSent) {
  const form = box.querySelector('[data-form]');
  const sent = box.querySelector('[data-sent]');
  const status = box.querySelector('[data-status]');
  const resetCheck = checker(form);
  const error = (text) => {
    status.textContent = text;
    status.style.color = '#aa3220';
    status.hidden = false;
  };
  form.addEventListener('focusin', () => track('contact', where), { once: true });
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const send = form.querySelector('[data-send]');
    send.disabled = true;
    send.textContent = 'sending…';
    const body = new FormData(form);
    body.append('visitor', visitorId());   // so the note is linked to this visit
    try {
      const response = await fetch(form.action, { method: 'POST', body });
      const reply = await response.json().catch(() => ({}));
      if (!response.ok || !reply.ok) {
        error(reply.error || "Couldn't send that. Try again in a bit?");
        return;
      }
      track('sent', where);
      form.reset();
      form.hidden = true;
      sent.hidden = false;
      onSent(sent);
    } catch (err) {
      error("Couldn't reach the mailbox. Check your connection and try again?");
    } finally {
      resetCheck();
      send.disabled = false;
      send.textContent = 'send';
    }
  });
}
wire(contact, 'mailbox', (sent) => {
  state.mailSent = true;               // raises the flag on the mailbox
  sent.querySelector('[data-close]').focus();
});
wire(document.getElementById('list-contact'), 'list', () => { state.mailSent = true; });
