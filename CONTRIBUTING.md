# Contributing

Thanks for helping make VoiceoverSync better.

- **Bug reports:** open an issue with the smallest `words.json` (or audio
  description) that reproduces the problem, plus what you expected.
- **Features:** open an issue first so we can agree on the shape before
  you write code.
- **Pull requests:** keep them focused, add or update tests in `tests/`,
  and run them before submitting:

  ```bash
  python3 -m unittest discover -s tests -v
  ```

- **Style:** plain Python, standard library first. New dependencies need
  a good reason — the tool should stay installable in one command.
