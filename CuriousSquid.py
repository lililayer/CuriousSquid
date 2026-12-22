import pycurl
from io import BytesIO
import requests
import subprocess
import random
import click
import json
from io import StringIO
import os

###########################################
### COLLECT DATA FROM STARTING TENTACLE ###
###########################################

es = []
sirens = []
starting_Sirens = []
def DisassembleEntreprises(content, silent_mode = False):
    entreprises = content.split('\n')
    if entreprises[len(entreprises)-1] == '':
        entreprises.remove('')
    if not silent_mode:
        print(f'Companies : \n {entreprises}')
        print('\033[0m')
    return entreprises
    

########################
### TENTACLE FILTERS ###
########################

def check_url_exists(url):
    try:
        response = requests.head(url, allow_redirects=True)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

### FORTUNE FILTER ###

matches = []
def GetFortuneMatches(c_name):
    url = f'https://fortune.com/company/{c_name}/'
    if not check_url_exists(url):
        print(f'\033[0;91m Fortune 500 not matched ! ({url}) \033[0m')
        return -1
    print(f'\033[1;32m FORTUNE 500 MATCHED : {url} \033[0m')
    matches.append(url)
    return url

def GetMatchContent():
    c = pycurl.Curl()
    c.setopt(c.URL, url)
    http_response_code = None
    b = BytesIO()
    headers = []
    headers.append('accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8')
    headers.append('accept-language: fr-FR,fr;q=0.9')
    headers.append('cache-control: no-cache')
    headers.append('pragma: no-cache')
    headers.append('priority: u=0, i')
    headers.append('referer: https://fortune.com/ranking/global500/')
    headers.append('sec-ch-ua: "Not)A;Brand";v="8", "Chromium";v="138", "Brave";v="138"')
    headers.append('sec-ch-ua-mobile: ?0')
    headers.append('sec-ch-ua-platform: "Linux"')
    headers.append('sec-fetch-dest: document')
    headers.append('sec-fetch-mode: navigate')
    headers.append('sec-fetch-site: same-origin')
    headers.append('sec-fetch-user: ?1')
    headers.append('sec-gpc: 1')
    headers.append('upgrade-insecure-requests: 1')
    headers.append('user-agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36')
    
    c.setopt(c.HTTPHEADER, headers)
    c.setopt(c.WRITEDATA, b)
    try:
        c.perform()
        http_response_code = c.getinfo(pycurl.HTTP_CODE)
        print(http_response_code)
    except:
        print(f"{e}")
    finally:
        c.close()
    return 0

def GetFortuneInfoAll(es):
    print('\nChecking matches :\n')
    i = 1
    l = len(es)
    for e in es:
        print("\033[0m\n\033[3;90m" + str(i) + " / " + str(l) + "...")
        print('\033[3;90m'+e+'\033[0m')
        company_name = e.replace(' ', '-').lower()
        GetFortuneMatches(company_name)
        if '-sas' in company_name:
            GetFortuneMatches(company_name.replace('-sas', ''))
        if '-sa' in company_name:
            GetFortuneMatches(company_name.replace('-sa', ''))
        if 'sci-' in company_name:
            GetFortuneMatches(company_name.replace('sci-', ''))
        if 'france-sa' in company_name:
            GetFortuneMatches(company_name.replace('france-sa', ''))
        i += 1
    
    if(len(matches) > 0):
        print(f'\nmatches : {matches}\n')
    else:
        print('No match found...\n')
        return -1
    return 0

### FORBES FILTER ###

ceos = []
def CheckCEO(_p):
    url = f'https://www.forbes.com/profile/{_p}/'
    print('\033[3;90mChecking for : ' + _p + '\033[0m')
    if check_url_exists(url):
        print("\033[1;32mMATCHED ! " + url + '\033[0m')
        ceos.append(url)
    else:
        print('\033[0;91mNot matched for ' + url + '\033[0m')
        
    url = f'https://www.forbes.com/sites/forbeswealthteam/article/{_p}-definitive-guide/'
    if check_url_exists(url):
        print("\033[1;32mMATCHED ! " + url + '\033[0m')
        ceos.append(url)
    else:
        print('\033[0;91mNot matched for ' + url + '\033[0m')

def AnalysePersonalities(personalities):
    ps = personalities.split('\n')
    if ps[len(ps)-1] == '':
        ps.remove('')
    print(ps)
    print('\033[0m')
    i = 1
    l = len(ps)
    for _p in ps:
        print("\033[0m\n\033[3;90m" + str(i) + " / " + str(l) + "...")
        CheckCEO(_p)
        i += 1
    if len(ceos) == 0:
        print('\n\033[1;91mNo personnalities founded on forbes...' + '\033[0m')
        return 0
    print('\nFounded personnalities :')
    print(ceos)
    return 1

### BODAC ###

class BRecord:
    def __init__(self, ri, ts, fl, t):
        self.recordid = ri
        self.record_timestamp = ts
        self.familleavis_lib = fl
        self.text = t
        
def Bodacc(default_siren):
    print('bodacc-datadila.opendatasoft.com')
    sir = str(input(f"Setup siren ({default_siren}) > "))
    if sir == "" or sir == None:
        sir = str(default_siren)
    url = f"https://bodacc-datadila.opendatasoft.com/api/records/1.0/search/?dataset=annonces-commerciales&q={sir}&rows=999"
        
    c = pycurl.Curl()
    c.setopt(c.URL, url)
    http_response_code = None
    b = BytesIO()
    c.setopt(c.WRITEDATA, b)
    try:
        c.perform()
        http_response_code = c.getinfo(pycurl.HTTP_CODE)
        if http_response_code == 200:
            print("HTTP RESPONSE CODE OK...\n")
            response_body = b.getvalue().decode('utf-8')
            json_response = json.loads(response_body)
            records = json_response['records']
            brs = []
            text = ""
            i = 0
            print('\t ID \t|\tRECORDID \t\t\t\t : RECORD_TIMESTAMP\t\t (FAMILLEAVIS_LIB)')
            for r in records:
                br = BRecord(r['recordid'], r['record_timestamp'], r['fields']['familleavis_lib'], json.dumps(r, indent=2, ensure_ascii=False))
                brs.append(br)
                print("\t" + str(i) + "\t|\t" + br.recordid + " : " + br.record_timestamp + " \t (" + br.familleavis_lib + ")")
                i+=1
            p = False
            while not p:
                try:
                    _input = int(input("show ID (-1 = main menu) > "))
                    if _input == -1: 
                        p = True;
                    else:
                        print(brs[_input].text + '\n')
                except:
                    print("bad format / index out of range")
    except Exception as e:
        print(f"{e}")
    finally:
        c.close()
    return 0

### OFFSHORES LEAKS ###

def OffshoresGrep(filename, search):
    #os.system(f"cat {filename} | grep -i \"{search}\"")
    cmd = ['cat', filename]
    cat_result = subprocess.run(cmd, capture_output=True, text=True)
    cmd = ['grep', '-i', search]
    grep_result = subprocess.run(cmd, input=cat_result.stdout, capture_output=True, text=True)
    return grep_result.stdout

def OffshoresAutoMode(startContent):
    folder = "./Rscs/offshores/"
    files = [ folder + "nodes-addresses.csv", folder + "nodes-entities.csv", folder + "nodes-intermediaries.csv", folder + "nodes-officers.csv", folder + "nodes-others.csv", folder + "relationships.csv"]
	
    companies = DisassembleEntreprises(startContent, True)
    print("This may take a few minutes...")
    gs = [""]
    for f in files:
        print(f"CHECKING IN {f}...\n")
        for c in companies:
            g = OffshoresGrep(f, c)
            if not g in gs:
                print(f"\033[3;90m {c} \033[0m")
                print(g)
                gs.append(g)
    return 0

###################
### APPLICATION ###
###################

### APPLICATION FUNCTIONS ###

### Display Starting Tentacle Data ###
def F(allStartOutputFile):
    os.system(f"gnome-terminal -- less {allStartOutputFile}")
    return 0

### Manual search   ###
def G(allStartOutputFile):
    search = str(input('\033[0;95msearch > '))
    print('\033[0m')
    cmd = ['cat', allStartOutputFile]
    result2 = subprocess.run(cmd, capture_output=True, text=True)

    cmd = ['grep', '-i', search]
    result3 = subprocess.run(cmd, input=result2.stdout, capture_output=True, text=True)
    print(result3.stdout)
    print(result3.stderr)
    return 0

### Get Forbes infos ###
def B(startingOutputPersonalitiesFile):
    print('\033[3;90mDisassembling personalities :')
    f = open(startingOutputPersonalitiesFile)
    personalities = f.read()
    f.close()
    AnalysePersonalities(personalities)
    return 0

### Get Fortunes infos ###
def T(startContent):
    print('\033[3;90mDisassembling companies :')
    es = DisassembleEntreprises(startContent)
    # get fortune infos :
    print('Getting infos, please wait...')
    GetFortuneInfoAll(es)
    return 0

### Offshore ###
def L(startContent):
    i = str(input(" Automatic / Manual (A/m) > ")).lower()
    if i == 'm':
        os.system("gnome-terminal -- python3 offshores_filter.py")
    else:
        OffshoresAutoMode(startContent)
    return 0

### SqdEyes ###
def I(sir):
    os.system(f"gnome-terminal -- bash -c \"python3 ./SqdEyes/SqdEyes.py -d \"./SqdEyes\" -s {sir}; read -p 'Press <enter> to exit...'\"")

### APPLICATION MAIN ### 
version = "1.7.2-22.12"
cmds = '#hefgbtsli'
@click.command()
@click.option('-s', default="", help='Company\'s siren to investigate (format integer : xxxxxxxxx)')
def main(s):
    session_id = random.randrange(0, 100000)
    
    ### GET Start infos ###
    print('\n\033[1;36m INITIALISATION (StartingTentacle.py)...\033[0m')
    
    # Generate file with StartingTentacle
    startingOutputCompaniesFile = f'./Outputs/soe_{session_id}.txt'
    startingOutputPersonalitiesFile = f'./Outputs/sop_{session_id}.txt'
    result = subprocess.run(['python3', 'StartingTentacle.py', '-s', s, '-o', startingOutputCompaniesFile, '-p', startingOutputPersonalitiesFile], capture_output=True, text=True)
    
    # Retrieve StartingTentacle results
    allStartOutputFile = f'./Outputs/soa_{session_id}.txt'
    with open(allStartOutputFile, "w") as file:
        file.write(result.stdout)
        
    # Check for StartingTentacle errors
    full_text = ""
    if "An error occurred" in result.stdout: 
        print("\033[1;91m" + result.stdout + "\033[0m")
        print("EXIT ERROR")
        exit()
    else:
        full_text = result.stdout
    print(result.stderr)
    
    # Retrieve StartingTentacle companies data only
    f = open(startingOutputCompaniesFile)
    startContent = f.read()
    f.close()
    
    # Display my awesome title
    print("\n\033[1;34m ███████╗██╗   ██╗███╗   ██╗ █████╗ ██████╗ ███████╗███████╗    ██████╗ ██████╗  ██████╗      ██╗███████╗ ██████╗████████╗\n ██╔════╝╚██╗ ██╔╝████╗  ██║██╔══██╗██╔══██╗██╔════╝██╔════╝    ██╔══██╗██╔══██╗██╔═══██╗     ██║██╔════╝██╔════╝╚══██╔══╝\n ███████╗ ╚████╔╝ ██╔██╗ ██║███████║██████╔╝███████╗█████╗      ██████╔╝██████╔╝██║   ██║     ██║█████╗  ██║        ██║   \n ╚════██║  ╚██╔╝  ██║╚██╗██║██╔══██║██╔═══╝ ╚════██║██╔══╝      ██╔═══╝ ██╔══██╗██║   ██║██   ██║██╔══╝  ██║        ██║   \n ███████║   ██║   ██║ ╚████║██║  ██║██║     ███████║███████╗    ██║     ██║  ██║╚██████╔╝╚█████╔╝███████╗╚██████╗   ██║   \n ╚══════╝   ╚═╝   ╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝     ╚══════╝╚══════╝    ╚═╝     ╚═╝  ╚═╝ ╚═════╝  ╚════╝ ╚══════╝ ╚═════╝   ╚═╝   \033[0m\n")
    
    #####################################################################################################
    #                                            CONSOLE                                                #
    #####################################################################################################
    # Show version
    global version
    print(f"\n\033[1;36m CURIOUS SQUID {version}\n\033[0m")
    
    # Set up console main menu texts
    in_console = True
    console_help =  '\n\033[1;36m [char] Command :\033[0m\n'
    console_help += '\033[0m\n\t\033[1;35m[e]\033[0m\033[3;95m Exit'
    console_help += '\033[0m\n\t\033[1;35m[f]\033[0m\033[3;95m Show StartingTentacle infos'
    console_help += '\033[0m\033[0;95m\n\n\tImplemented tools :' + '\033[0m\t\t\033[1;95m|\033[0m\033[0;95m\tStartingTentacle filters :'
    console_help += '\033[0m\n\t\t\033[1;35m[g]\033[0m\033[3;95m Grep\033[0m\t\t\033[1;95m|\033[0m\t\t\033[1;35m[b]\033[0m\033[3;95m Forbes'
    console_help += '\033[0m\n\t\t\033[1;35m[s]\033[0m\033[3;95m BODACC\033[0m\t\t\033[1;95m|\033[0m\t\t\033[1;35m[t]\033[0m\033[3;95m Fortune'
    console_help += '\033[0m\n\t\t\033[1;35m[i]\033[0m\033[3;95m SQDEyes\033[0m\t\t\033[1;95m|\033[0m\t\t\033[1;35m[l]\033[0m\033[3;95m Offshore leaks'
    print('\033[0m\n\033[1;35m [h]\033[0m\033[3;95m type \'h\' to show help\033[0m')
    main_console = '\033[0m\n\033[0;95m > \033[0m\033[4;95m'
    
    ### Console loop ###
    while in_console:
        # Get input
        i = str(input(main_console))
        print('\033[0m')
        # Avoid useless inputs
        if not i in cmds or len(i) != 1:
            print('\033[1;91mBad format !\033[0m')
        else:
            # help
            if i == 'h':
                print(console_help)
            # exit
            if i == 'e':
                in_console = False
            # Show raw data
            if i == 'f':
                F(allStartOutputFile)
            # Grep filtering
            if i == 'g':
                G(allStartOutputFile)
            # Forbes filtering
            if i == 'b':
                B(startingOutputPersonalitiesFile)
            # Fortune filtering
            if i == 't':
                T(startContent)
            # Get BODDAC's notifications
            if i == 's':
                Bodacc(s)
            # Open offshores leaks filter
            if i == 'l':
                L(startContent)
            # Find pappers open documents
            if i == 'i':
                I(s)
    # Exits
    print("\033[0m Exiting...")
    exit()
    return
if __name__ == '__main__':
    main()
    print("Exiting...")
    exit()
