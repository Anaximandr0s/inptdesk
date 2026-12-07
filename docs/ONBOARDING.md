# Day 1

Welcome. Work through this list in order.

- [ ] Fork the repository, then clone your fork.
- [ ] Create a virtual environment and install the project, including the `dev` extra. The README explains how; if it is wrong, fixing it is part of your first ticket.
- [ ] Try the tool on `examples/tickets.json`.
- [ ] Run the tests: `pytest -m "not ticket12"` must be green.
- [ ] Read [WORKFLOW.md](WORKFLOW.md).
- [ ] Create your team key pair (below).
- [ ] Open your own **Onboarding** ticket (Issues, New issue, Onboarding), paste your public key and note the ticket number.
- [ ] Take on INPT-12. Its acceptance tests are `pytest -m ticket12`.

## Your team key pair

The team sends you private notes in public places, encrypted so that only you can read them.

```bash
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out ~/inptdesk.key
openssl pkey -in ~/inptdesk.key -pubout
```

Paste the output of the second command into your ticket. Keep `~/inptdesk.key` to yourself and never commit it. To open a note saved as base64 text in `note.txt`:

```bash
base64 -d note.txt | openssl pkeyutl -decrypt -inkey ~/inptdesk.key -pkeyopt rsa_padding_mode:oaep
```

## Your first pull request

The verification bot accepts it when all of these hold:

- The description contains `Closes #N`, where `N` is your onboarding ticket.
- That ticket holds your public key.
- Only `src/inptdesk/parser.py`, `README.md` and files under `docs/` change, at most 200 lines.
- INPT-12 passes, including inputs you have not seen.
- The README install instructions are correct.

The bot replies on the pull request and closes it without merging, so that the next colleague starts from the same ticket.
