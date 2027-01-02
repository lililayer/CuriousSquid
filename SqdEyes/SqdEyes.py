import os 
import json
import click
import shlex
import shutil
import inspect
from ast import literal_eval
from pathlib import Path

############
### DATA ###
############
cmps = []
class CMPDATA:
    def __init__(self, _name, _description):
        self.name = _name
        self.description = _description
        cmps.append(self)
    def __str__(self):
        return f"\033[1;36mCOMPANY = {self.name} ; DESC : {self.description}\033[0m"
def CheckCMPExistsByName(name):
    for cmp in cmps:
        if cmp.name == name:
            return cmp
    return None

docs = []
class DOCDATA:
    def __init__(self, _path, _groupe, _entreprise, _date, _doctype, append_global=True):
        self.path = _path
        self.groupe = _groupe
        self.entreprise = _entreprise
        self.date = _date
        self.doctype = _doctype
        if append_global:
            docs.append(self)
    def __str__(self):
        return f"\033[1;35mPATH = {self.path} ; GROUP = {self.groupe} ; COMPANY = {self.entreprise} ; DATE = {self.date} ; TYPE = {self.doctype}\033[0m"

urls = {}
class URLDATA:
    def __init__(self, url, description):
        self.url = url
        self.description = description
        urls[url] = self
    def __str__(self):
        return f"URL : {self.url} \t DESCRIPTION : {self.description}"

def UPDATEDOCS(path, d):
    file = open(path)
    text = file.read()
    file.close()
    cmps = []
    docs = []
    data = json.loads(text)
    for document in data["documents"]:
        DOCDATA(document["path"], document["groupe"], document["entreprise"], document["date"], document["doctype"])
    for cmp in data["societes"]:
        CMPDATA(cmp["name"], cmp["type"])

# get a list of documents from a siren
def request_maker(s, d):
    content  = "#!/bin/bash\n\n"
    content += "# modify 'siren=xxxxxxxxx' and page=x in the url below to adapt the script to the targeted compagny and files lists\n"
	content += "# Please set <TOKEN> as API Token in the url bellow\n"
    content += "curl 'https://api.pappers.ai/v2/recherche-documents?api_token=<TOKEN>&q=&siren="+s+"&tri_documents_date_depot_tous=desc&page=1&per_page=10' \\\n"
    content += "  --compressed \\\n"
    content += "  -H 'User-Agent: Mozilla/5.0 (X11; Linux x86_64; rv:140.0) Gecko/20100101 Firefox/140.0' \\\n"
    content += "  -H 'Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8' \\\n"
    content += "  -H 'Accept-Language: fr,fr-FR;q=0.8,en-US;q=0.5,en;q=0.3' \\\n"
    content += "  -H 'Accept-Encoding: gzip, deflate, br, zstd' \\\n"
    content += "  -H 'DNT: 1' \\\n"
    content += "  -H 'Connection: keep-alive' \\\n"
    content += "  -H 'Upgrade-Insecure-Requests: 1' \\\n"
    content += "  -H 'Sec-Fetch-Dest: document' \\\n"
    content += "  -H 'Sec-Fetch-Mode: navigate' \\\n"
    content += "  -H 'Sec-Fetch-Site: none' \\\n"
    content += "  -H 'Priority: u=0, i' \\\n"
    content += "  -H 'Pragma: no-cache' \\\n"
    content += "  -H 'Cache-Control: no-cache' \\\n"
    content += f"  -o {d}/output.json\n"
    with open(f"{d}/page_request.sh", "w") as f:
        f.write(content)
        
#################################
### CONSOLE COMMAND INTERFACE ###
#################################
def format_signature(method):
    try:
        return str(inspect.signature(method))
    except (TypeError, ValueError):
        return "(...)"
class Commands:
    def __init__(self, s, d):
        self.siren = s
        self.dossier = d
        self.latesturls = []
        self.urls = []
    ### search for any corelated items in saved companies and documents ###
    def search(self, query = ""):
        if query == "":
            print("usages : \n\tsearch <query>\n\tsearch query=<value>")
            return
        found = False
        for item in cmps:
            if query.lower() in str(item).lower():
                print(item)
                found = True
        for item in docs:
            if query.lower() in str(item).lower(): 
                print(item)
                found = True
        if not found:
            print("No matches found.")
    ### interract with data from request_maker ###
    def request(self):
        request_maker(self.siren, self.dossier)
        os.system(f"nano {self.dossier}/page_request.sh")
        print("REQUESTING...")
        os.system(f"{self.dossier}/page_request.sh")
        print("DONE")
        path = f"{self.dossier}/output.json"
        raw = ""
        with open(f"{path}", "r") as file:
            raw = file.read()
        data = json.loads(raw)
        if "error" in data:
            print("PAPPERS :\n"+raw)
        i = 0
        self.latesturls = []
        for item in data["resultats"]:
            if item["type"] == "acte":
                print("\n\033[1;35m["+str(i)+"] Type : " + item["titres"][0]["type"] + f"\n\t\033[1;95m => \033[0m\033[3;95murl https://www.pappers.fr/document/telecharger?token={item['token']}&visualiser\033[0m")
                self.latesturls.append(f"https://www.pappers.fr/document/telecharger?token={item['token']}")
                i += 1
    ### show every possibilities by type ###
    def show(self, arg = ""):
        p = ["docs", "doctypes", "cmps", "cmpnames", "cmpdesc", "cmpgroups", "urls", "tmpdocs"]
        if arg == "":
            print(f"usage : show <{'/'.join(map(str, p))}>")
            return
        if arg not in p:
            print(f"{arg} not in list : {' '.join(map(str, p))}")
            return
        r = []
        if arg == "urls":
            for urldata in urls.values():
                print(str(urldata))
            return
        if arg == "docs":
            i = 0
            for doc in docs:
                print("["+str(i)+"]", str(doc))
                i += 1
        if arg == "cmps":
            for cmp in cmps:
                print(str(cmp))
        if arg == "tmpdocs":
            if len(self.latesturls) == 0:
                print("You didn't requested anything to show here about yet.")
                return
            i = 0
            for url in self.latesturls:
                r.append(f"[{i}] => {url}")
                i+=1
        else:
            for cmp in cmps:
                if arg == "cmpnames" and not cmp.name in r:
                    r.append(cmp.name)
                if arg == "cmpdesc" and not cmp.description in r:
                    r.append(cmp.description)
            for doc in docs:
                if arg == "cmpgroups" and not doc.groupe in r:
                    r.append(doc.groupe)
                if arg == "doctypes" and not doc.doctype in r:
                    r.append(doc.doctype)
        print('\n\t', '\n\t '.join(map(str, r)))
    ### add a requested file in collection
    def addurl(self, index=-1):
        if not isinstance(index, int):
            print("bad index format ! (an integger is expected")
            return
        if index == -1:
            print("usages : \n\taddurl <tmpdoc#>\n\taddurl index=<tmpdoc#>")
            return
        if len(self.latesturls) == 0:
            print("You didn't requested anything for now, please try a request first.")
            return
        if index >= len(self.latesturls):
            print("index out of range")
            return
        url = self.latesturls[index]
        if not url in urls.keys():
            descr = str(input("description > "))
            URLDATA(url, descr)
            return
        else:
            print("url already in list : ")
            print(str(urls.get(url)))
            return
    def addcmp(self, cmp):
        print(cmp, "=> new company {")
        _description = str(input("\t\tcompany description > "))
        print("\t}")
        CMPDATA(cmp, _description)
        return
    def editcmp(self, cmp=""):
        if cmp == "":
            print("usages : \n\teditcmp <cmp_name>\n\teditcmp cmp=<cmp_name>")
            return
        for _cmp in cmps:
            if _cmp.name == cmp:
                _name = str(input("\tname > "))
                if _name == "": _name = _cmp.name
                _description = str(input("\tdescription > "))
                if _description == "": _description = _cmp.description
                _cmp.name = _name
                _cmp.description = _description
                return
        print("" + str(cmp) + " not found in collection")
        return
    def deletecmp(self, cmp=""):
        if cmp == "":
            print("usages : \n\tdeletecmp <cmp_name>\n\tdeletecmp cmp=<cmp_name>")
            return
        index = -1
        i = 0
        for _cmp in cmps:
            if _cmp.name == cmp:
                index = i
                break
            i += 1
        if index == -1:
            print("" + str(cmp) + " not found in collection")
            return
        print("are you sure you want to delete this cmpdata ?\n", cmps[i])
        r = str(input(" (y/N) > "))
        if r == "y": 
            cmps.pop(index)
            print("item removed")
        else: 
            print("canceled")
        return
    def adddoc(self, path):
        p = Path(path)
        if not p.exists():
            print("This path doesnt exists.\n", p)
            return
        if p.suffix != ".pdf":
            print("This file isn\'t a PDF")
            return
        folder = self.dossier + "/documents"
        nombre = sum(1 for p in Path(folder).iterdir() if p.is_file())
        new_path = folder + "/" + str(nombre) + ".pdf"
        print(new_path, "=> {")
        _groupe = str(input("\tgroupe > "))
        _entreprise = str(input("\tcompany > "))
        if not CheckCMPExistsByName(_entreprise):
            self.addcmp(_entreprise)
        _date = str(input("\tdate > "))
        _doctype = str(input("\tdoctype > "))
        print("}")
        shutil.copy2(path, new_path)
        DOCDATA(new_path, _groupe, _entreprise, _date, _doctype)
    def editdoc(self, index=-1):
        if not isinstance(index, int):
            print("bad index format ! (an integger is expected")
            return
        if index == -1:
            print("usages : \n\teditdoc <doc#>\n\teditdoc index=<doc#>")
            return
        if len(docs) == 0:
            print("There is no document stored yet")
            return
        if index >= len(docs):
            print("index out of range")
            return
        # edit doc
        prevDoc = docs[index]
        _path = str(input("PATH ("+prevDoc.path+") > "))
        if (_path == ""): _path = prevDoc.path;
        _groupe = str(input("GROUP ("+prevDoc.groupe+") > "))
        if (_groupe == ""): _groupe = prevDoc.groupe;
        _entreprise = str(input("COMPANY ("+prevDoc.entreprise+") > "))
        if (_entreprise == ""): _entreprise = prevDoc.entreprise;
        if not CheckCMPExistsByName(_entreprise):
            self.addcmp(_entreprise)
        _date = str(input("DATE ("+prevDoc.date+") > "))
        if (_date == ""): _date = prevDoc.date;
        _doctype = str(input("DOCTYPE ("+prevDoc.doctype+") > "))
        if (_doctype == ""): _doctype = prevDoc.doctype;
        # apply
        d = DOCDATA(_path, _groupe, _entreprise, _date, _doctype, append_global=False)
        docs[index] = d
        return
    def deletedoc(self, index=-1):
        if not isinstance(index, int):
            print("bad index format ! (an integger is expected")
            return
        if index == -1:
            print("usages : \n\tdeletedoc <doc#>\n\tdeletedoc index=<doc#>")
            return
        if len(docs) == 0:
            print("There is no document stored yet")
            return
        if index >= len(docs):
            print("index out of range")
            return
        # edit doc
        print("are you sure you want to delete doc#"+str(index)+"\n"+str(docs[index]))
        r = str(input(" (y/N) > "))
        if r == "y": 
            docs.pop(index)
            print("item removed")
        else: 
            print("canceled")
        return
    def save(self):
        data = {}
        i = 0
        data["societes"] = []
        for cmp in cmps:
            c = {
                "name":cmp.name, 
                "type":cmp.description
            }
            data["societes"].append(c)
            i += 1
        i = 0
        data["documents"] = []
        for doc in docs:
            d = {
                "path":doc.path,
			    "groupe":doc.groupe,
			    "entreprise":doc.entreprise,
			    "date":doc.date,
			    "doctype":doc.doctype
            }
            data["documents"].append(d)
            i += 1
        path = self.dossier + "/links.json"
        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=2)

#######################
### CONSOLE METHODS ###
#######################
def parse_value(text):
    try:
        return literal_eval(text)
    except (ValueError, SyntaxError):
        return text

def run_console(target):
    methods = {
        name: getattr(target, name)
        for name, method in vars(type(target)).items()
        if not name.startswith("_") and callable(method)
    }
    def show_help():
        print("Available commands :")
        print("  help")
        print("  quit")
        print("  exit")
        for name, method in methods.items():
            description = inspect.getdoc(method) or ""
            print(f"  {name}{format_signature(method)}")
            if description:
                print(f"    {description}")
    print("Type 'help' to list every command.")
    while True:
        try:
            parts = shlex.split(input("> "))
        except ValueError as exc:
            print(f"Input error: {exc}")
            continue
        if not parts:
            continue
        command, *arguments = parts
        if command in {"quit", "exit"}:
            break
        if command == "help":
            show_help()
            continue
        method = methods.get(command)
        if method is None:
            print(f"Unknown command: {command}. Type 'help' to list commands.")
            continue
        #try:
        positional = []
        kwargs = {}
        for argument in arguments:
            if "=" in argument:
                key, value = argument.split("=", 1)
                kwargs[key] = parse_value(value)
            else:
                positional.append(parse_value(argument))
        result = method(*positional, **kwargs)
        if result is not None:
            print(result)
        #except (ValueError, TypeError) as exc:    print(f"Could not run command: {exc}")

@click.command()
@click.option('-d', default="", help='working directory')
@click.option('-s', default="", help='siren')
def main(d, s):
    print("INIT...")
    UPDATEDOCS(f"{d}/links.json", d)
    run_console(Commands(s, d))

if __name__ == '__main__':
    main()
