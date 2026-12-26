# Contributing

Thanks for helping small COD sellers lose less money on refused parcels.

- Keep it standard-library only and offline: customer names, phones and
  addresses must never leave the seller's machine.
- Every scoring point must come with a plain-words reason a seller can
  act on. No black-box scores.
- Add a test for every new signal, and run
  `python3 -m unittest discover -s tests -v` before opening a PR.
- New country phone rules are welcome: add them as a separate validator
  with tests, do not weaken the Pakistan checks.
- Please do not add features that label a buyer a fraudster. This tool
  decides *confirm first*, it does not accuse people.
