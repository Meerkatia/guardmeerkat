const A = 'reading';
module.exports = {
  APPS: { reading: 'reading' },
  DROP: [/\.md$/i, /^screenshots\//, /\.(png|jpe?g|webp|gif|ico)$/i, /(^|\/)\.gitignore$/, /^analytics\/tests\.py$/, /^analytics\/encrypted_fields\.py$/],
  EDITS: [
    [A, /^analytics\/models\.py$/, 'from .encrypted_fields import EncryptedTextField\n', '\n'],
    [A, /^analytics\/views\.py$/, 'from django.core.cache import cache\nfrom django.utils.crypto import salted_hmac\n', '\n\n'],
    [A, /login\.html$/, /\n\s*\.login-alert \{[\s\S]*?\n\}/, ''],
    [A, /login\.html$/, /\n\s*\{% if error_message %\}[\s\S]*?\{% endif %\}/, ''],
    [A, /^requirements\.txt$/, /^(cryptography|cffi|pycparser)==.*\n/gm, ''],
    [A, /^analytics\/security_signals\.py$/, 'reading_lab.security', 'reading_room.security'],
    [A, /^analytics\/security_signals\.py$/, 'reading-lab-security-events', 'reading-room-security-events'],
    [A, /\.(html|css)$/, 'Reading Lab', 'Reading Room'],
    [A, /dashboard\.html$/, 'YOUR READING LAB', 'YOUR READING ROOM'],
    [A, /dashboard\.html$/, 'READING LAB · Django course project ·', 'READING ROOM ·'],
    [A, /sidebar\.html$/, '<span class="brand-accent">lab</span>', '<span class="brand-accent">room</span>'],
  ],
};
