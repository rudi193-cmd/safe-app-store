# The oral history kit: the paperwork beside the software

What a historical society (or any club or group) keeps beside the software
when it records its elders' stories: who it tells what, what it writes
down, and what it does when someone asks. The software does the record
keeping (consent-register's grants, the Intake Desk's chains); these pages
are the part a person signs, reads aloud or files.

**These are templates, not legal advice.** Words in `[brackets]` are the
society's to fill in. Have someone who knows the law where the society
works read them before first use. The fuller legal reference, with its
confidence marked claim by claim, is
[law-gazelle's international obligations](../../apps/law-gazelle/docs/legal_obligations_intl.md);
these pages apply it to oral histories and do not repeat it.

| Page | Who it's for | When |
|---|---|---|
| [privacy-notice.md](privacy-notice.md) | the narrator, read aloud | at the start of every interview |
| [release.md](release.md) | the narrator, signed | after the interview, before anything is published |
| [volunteers.md](volunteers.md) | a student volunteer and their parent | before their first interview |
| [record-of-processing.md](record-of-processing.md) | the society's own file | once, kept current |
| [impact-assessment.md](impact-assessment.md) | the society's own file | before the program starts, and when it changes |
| [requests.md](requests.md) | whoever answers the society's mail | when someone asks to see, correct or remove what's held |

## Why a society in Nebraska keeps GDPR-shaped paperwork

The GDPR binds a society in the EU, or one that serves or tracks people
there. A county society in the United States is usually outside it. These
pages follow it anyway because it is the strictest common standard: a
program that meets it meets most others, and it is ready for the
societies that join later, some of them in Europe. Where United States
practice differs, each page says so.

The software already does much of what the law asks:

| The law asks (GDPR) | The software |
|---|---|
| consent that is specific, provable and as easy to withdraw as to give (Art. 7) | a grant per narrator, per level, sealed; a `none` grant withdraws it |
| an explicit yes for health, religion, politics and the like (Art. 9) | `sensitive` marks a file; it leaves only on a grant that says yes to that kind |
| a parent's yes for a child (Art. 8) | the desk's `taker_credit`, given by a parent with `--minor`; a child narrator's grant, consent-register's `--given-by`; each ends the day the child comes of age (`--of-age`) |
| access: what is held about me? (Art. 15) | `consent_register.py about --person NAME`; the desk's disclosure chains |
| correction (Art. 16) | the desk's `correct`, beside the claim, never over it |
| erasure (Art. 17) | `consent_register.py forget --person NAME` lists every file to delete |
| data kept on the machine, not sent abroad (Art. 25, Chapter V) | local first; `--not-to cloud` and `--not-to assistants` |
| the dead are outside it (Recital 27) | a sealed death, a tree's death year, and the 110-year line |
