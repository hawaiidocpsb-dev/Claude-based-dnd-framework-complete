srd/ - the rules source of record (NOT SHIPPED WITH THIS FRAMEWORK)

Download the System Reference Document 5.2.1 (the 2024 rules) from Wizards of the Coast.
It is released under the Creative Commons Attribution 4.0 International licence (CC BY 4.0).
Convert it to markdown and place the files here with these names (the ones _tools/srd.py indexes):

  spells.md  monsters-A-Z.md  animals.md  magic-items.md  equipment.md  feats.md  classes.md
  character-creation.md  character-origins.md  rules-glossary.md  playing-the-game.md
  gameplay-toolbox.md  monsters.md

Then run:  python3 _tools/srd.py build

Keep the licence's attribution with the files, in srd/_PROVENANCE.md, for example:
  "This work includes material from the System Reference Document 5.2.1 ("SRD 5.2.1")
   by Wizards of the Coast LLC, available at https://www.dndbeyond.com/srd. The SRD 5.2.1
   is licensed under the Creative Commons Attribution 4.0 International License,
   available at https://creativecommons.org/licenses/by/4.0/legalcode."
(Check the current official attribution wording on the SRD's own page.)
