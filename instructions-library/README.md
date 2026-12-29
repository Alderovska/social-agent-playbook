# Instruction library

Steps that let a person with no technical background connect an AI agent to their social media.

## Libraries
- `linkedin/`: a personal LinkedIn profile. Start with `linkedin/00-map.md`.
- `facebook/`: Facebook, Instagram and Meta ads. Start with `facebook/00-map.md`.

## Principles
1. The platform's official tools come first. Third-party services are only a fallback.
2. No IDs, passwords or tokens in the instructions. All your data lives in your setup record.
3. Every module ends with a check. Without it, the module isn't done.
4. Claude doesn't publish, launch, spend money or delete anything without a clear confirmation from a person.
5. We test instructions by going through the whole flow on a real account, and fix whatever breaks.

## Writing a new module
Copy `_template.md`. The first digit of the number is the section on the map.
