# Frostpane store

Plugins and themes that people share. Frostpane shows them in its window under **From other people**.

## Add your plugin

1. Write it, see [the example](plugins/world-clock). One folder is one plugin and its name is the `id` from `manifest.json`:

   ```
   plugins/my-plugin/
     manifest.json   id, name, version, author, description, permissions
     README.md       what people read before they install it
     LICENSE
     src/main.lua
     lang/cs.json    translations, optional
   ```

2. Check it: `python tools/build_index.py --check`
3. Send a pull request. After it is merged, the plugin appears in Frostpane within a few minutes.

To publish an update, raise `version` in `manifest.json`. People see an **Update** button.

A theme is one file, `themes/my-theme.json`, with `name` and `author`.

## Rules

- Only `.lua`, `.json`, `.md`, `.png` and `.jpg` files, at most 5 MB and 100 files. No programs, no DLLs.
- Ask only for the permissions that the plugin really uses. People see them before they install it.
- No plugins that pretend to be something else, no copied work without its license.
- Do not edit `index.json`, it is generated.

## For the maintainer

Merging a pull request publishes the code to everybody, so read `src/main.lua` first. Take extra care with the permissions `files`, `status`, `apps` and `power`. A plugin cannot use the internet or read what is inside files.

## Try it before publishing

Set `FROSTPANE_STORE` to this folder and start Frostpane: it reads the folder instead of GitHub.
