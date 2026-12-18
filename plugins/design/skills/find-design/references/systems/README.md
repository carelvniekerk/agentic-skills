# Your design systems

Put each of your own design systems in a folder of its own here, named with a lowercase slug.

```text
references/systems/
  my-brand/DESIGN.md
  client-x/DESIGN.md
```

`find-design` searches this folder before the GitHub collection.
It reads the `name:` and `description:` lines of each file's YAML frontmatter, so give both, on one line each, and put the brand and style words you would search for in the description.
The slug may contain lowercase letters, digits, dots, hyphens and underscores.
