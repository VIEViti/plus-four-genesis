# Plus Four: Genesis Ledger

A small experiment in traceable assistant memory. A correction changes what the
assistant should read today without deleting the original record. The demo uses
only fictional data and no AI service.

```sh
python genesis.py
python -m unittest -v
```

The example first records a blue launch badge and later corrects it to green.
The first value remains in history, while replay at the new trusted checkpoint
returns green. Replay at the old checkpoint still returns blue.

Each event hashes its sequence, key, value, and predecessor using SHA-256.
A checkpoint stores a count and tip digest. **Store a real checkpoint outside
the log and protect it independently.** Rewriting both the log and the checkpoint
can pass verification, and a valid hash does not prove a record is true. An
uncheckpointed tail is not included in the trusted current view.

This is an in-memory teaching demo, not durable storage, encryption, or a
production audit system. Do not put personal data in it: adding a correction
does not erase the old value.
