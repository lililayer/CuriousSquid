# CuriousSquid
Compagnie-related OSINT engine based on the pappers API

This framework is a work-in-progress, please contact me if you see anything to improve it.

Simultaneous filtering on French corporate networks : Fortune 500, Forbes, Offshore Leaks
and more...

## DEPENDENCIES
python librairies :
- os
- io
- ast
- csv
- json
- click
- shlex
- shutil
- pycurl
- random
- pathlib
- inspect
- requests
- subprocess


## INITIALISATION
The algorithm for filtering and searching through the leaked offshore company files requires the ICIJ's public dataset. You can download them on their official website :

https://offshoreleaks.icij.org/pages/database

and then extract all in `/Rscs/offshores`

... or you can use this bash script to do it automaticly :
```bash
chmod +x init_data.sh
./init_data.sh
```


## USAGE
Start the curious console with `-s` followed by the siren's compagny (9 digits strung together) :
```bash
python3 CuriousSquid.py -s <siren>
```


## FUNCTIONALITY
* StartingTentacle.py downloads the mapping data available for the given company on pappers.fr. It sorts the data and stores it in `/Outputs/` in three files:
  - `SOA_session.txt` contains the entire dataset,
  - `SOE_session.txt` contains the list of related companies,
  - `SOP_session.txt` contains the list of related individuals.
You can modify the way CuriousSquid use StartingTentacle options in its `main` function, and SqdEyes in `I` function (just above `main`).
* Curious Squid run first starting tentacle during its initialization.
Several tools are then available: 
  - [f] View raw data
  - [g] Search for keywords in StartingTentacle data
  - [b] Check if CuriousSquid finds any related individuals listed on the Forbes website
  - [t] Check if CuriousSquid finds any related companies listed on the Fortune website
  - [s] Search for data included in the BODACC database
  - [l] Check if certain companies appear in offshore money-laundering company leaks
  - [i] Open SQDEyes console (search for and manage administrative documents)
* SQDEyes stores and links files, so you can manage a local "database"
  - *help* - List every SQDEyes commands
  - *quit* / *exit* - Quit console
  - *search <query="">* - Search for keywords in links database
  - *request* - Submit a request to obtain a list of documents related to the specified company
  - *show \<arg\>* - Show every argument's related documents. Possible arguments : "docs", "doctypes", "cmps", "cmpnames", "cmpdesc", "cmpgroups", "urls", "tmpdocs"
  - *addurl \<index=-1\>* - You can add a URLDATA with any founded url from the last *request* (type *show tmpdocs* to see them) into a list available during the session, with a description linked to it. You can see them by typing *show urls*
  - *addcmp \<cmp\>* - Create a new CMPDATA with *<cmp>* as the company name, a description is then suggested. (A new CMPDATA is automatically asked when a DOCDATA is linked to a non existent CMPDATA)
  - *editcmp \<cmp\>* - Edit a CMPDATA
  - *deletecmp \<cmp\>* - Delete a CMPDATA
  - *adddoc \<path\>* - Add a new document to the database from specified path. It will be then duplicated in `SqdEyes/documents/` and serialized into a DOCDATA
  - *editdoc \<index\>* - Edit a DOCDATA
  - *deletedoc \<index\>* - Delete a DOCDATA
  - *save* - Save CMPDATAs and DOCDATAs into the `links.json` file

*Note : The console isn't calibrated to read multiple-words arguments. If you need to use more than one keyword at the same time, use *variable="value"* form.*

The request for SQDEyes document finding tool is customizable :
```bash
#!/bin/bash

# modify 'siren=xxxxxxxxx' and 'page=x' in the url below to adapt the script to the targeted compagny and files lists

curl 'https://api.pappers.ai/v2/recherche-documents?api_token=97a405f1664a83329a7d89ebf51dc227b90633c4ba4a2575&q=&siren=xxxxxxxxx&tri_documents_date_depot_tous=desc&page=1&per_page=10' \
  --compressed \
  -H 'User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0' \
  -H 'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8' \
  -H 'Accept-Language: fr,fr-FR;q=0.8,en-US;q=0.5,en;q=0.3' \
  -H 'Accept-Encoding: gzip, deflate, br, zstd' \
  -H 'DNT: 1' \
  -H 'Connection: keep-alive' \
  -H 'Upgrade-Insecure-Requests: 1' \
  -H 'Sec-Fetch-Dest: document' \
  -H 'Sec-Fetch-Mode: navigate' \
  -H 'Sec-Fetch-Site: none' \
  -H 'Priority: u=0, i' \
  -H 'Pragma: no-cache' \
  -H 'Cache-Control: no-cache' \
  -o ./SqdEyes/output.json
```

You can also freely run SqdEyes :
```bash
python3 SqdEyes -d <path/to/directory> -s <siren>
```
*Just make sure you get a `links.json` and a `documents/` in the specified directory.*
