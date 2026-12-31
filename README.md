# SE2 prototypes for Pulsar

Lists the prototypes of Keen's [SE2 Prototype Hub](https://github.com/KeenSoftwareHouse/Se2PrototypeHubandSkill) in
[Pulsar](https://github.com/SpaceGT/Pulsar)'s plugin menu for Space Engineers 2. Unofficial: not made or supported by Keen Software House
or by Pulsar.

## Add it to Pulsar

Needs Pulsar 2.5.1 or newer. Pulsar hides its **Sources** button until it is started with `-sources`. To always have it, put this line in a
file `flags.txt` in Pulsar's own folder, the one with `Modern.exe` (create the file if there is none):

```
-sources
```

This also turns it on for Space Engineers 1. For one game only, add `-sources` after `%command%` in its Steam launch options instead.

Then start the game, open **Plugins** and **Sources**. Under **Hubs** choose **Hub (Remote)**, click **+** and fill in:

| Field | Value |
|---|---|
| Name | `Keen prototypes` |
| Repository | `Denney-tech/SE2-Prototypes-for-Pulsar` |
| Revision | `main` |

Click **Add**, then **Apply**. The prototypes then appear under **Add plugin**, marked "(prototype)".

## What it does

- Every entry downloads Keen's own zip from
  [Keen's catalog](https://github.com/KeenSoftwareHouse/PrototypeHubCatalogPublic/releases/tag/catalog) and checks its SHA-256. No file of
  Keen's is stored here.
- `Loader/` starts the prototype in that zip, with Pulsar's Harmony instead of the one in the zip.
- A prototype runs from `Modern/Data/Prototypes/<name>` in Pulsar's folder. Its settings are there too, and stay when it is updated.
- A GitHub Action rebuilds the list from Keen's catalog every two hours. New prototypes appear and withdrawn ones go by themselves.

Prototypes are experiments: back up a world before you use one in it. Report faults of a prototype to Keen, faults of the list here.

## Licence

MIT, for the loader and the script. The prototypes belong to their authors.
