<img src="./assets/hero.svg" width="100%" alt="Gokul Iyer">

Hey, I'm Gokul. I study computer engineering in Mumbai, and I'm usually in Burp, resending the same request until it does something it shouldn't.

I like web apps, the APIs nobody documented, and AI agents, which will do almost anything if you ask the right way. When I get tired of finding something by hand, I write a tool for it. Then I try to break the tool.

All of it in scope, all of it with permission.

<a href="https://www.linkedin.com/in/gokul-iyer-6b1a59202/"><img src="./assets/icon-linkedin.svg" width="20" height="20" alt="" align="top"></a> <a href="https://www.linkedin.com/in/gokul-iyer-6b1a59202/">LinkedIn</a> &nbsp;&nbsp; <a href="mailto:gokuliyer11@gmail.com"><img src="./assets/icon-gmail.svg" width="20" height="20" alt="" align="top"></a> <a href="mailto:gokuliyer11@gmail.com">Email</a>

## Things I've built

<table>
<tr>
<td width="27%"><a href="https://github.com/Gokul0211/Defense-in-Depth-Architecture-for-Secure-Conversational-AI"><img src="./assets/dida.svg" width="100%" alt="Five nested layers, each stopping an attack"></a></td>
<td valign="top">

### [DIDA](https://github.com/Gokul0211/Defense-in-Depth-Architecture-for-Secure-Conversational-AI)

Five layers of checks around an AI agent: the prompt, the documents it reads, the conversation, its tool calls and its replies. Runs on local models, on a 4 GB laptop GPU.

In the last full run it blocked 58 of 59 attacks and none of the 529 normal requests.

</td>
</tr>
<tr>
<td width="27%"><a href="https://github.com/Gokul0211/Shadow-Endpoints"><img src="./assets/shadow-endpoints.svg" width="100%" alt="A torch beam revealing hidden API paths"></a></td>
<td valign="top">

### [Shadow Endpoints](https://github.com/Gokul0211/Shadow-Endpoints)

Finds API endpoints that single-page apps build at runtime, so grepping the JavaScript misses them. It reads the code, unpacks source maps, then watches the app in a real browser.

</td>
</tr>
<tr>
<td width="27%"><a href="https://github.com/Gokul0211/Vigil"><img src="./assets/vigil.svg" width="100%" alt="An eye watching code being written and striking one bad line"></a></td>
<td valign="top">

### [Vigil](https://github.com/Gokul0211/Vigil)

Sits between Claude Code and your disk. A fast model blocks the obvious stuff, like hardcoded keys, before the file is written. A slower one looks for logic flaws across the whole session.

</td>
</tr>
<tr>
<td width="27%"><a href="https://github.com/Gokul0211/cicd-analyzer"><img src="./assets/cicd-analyzer.svg" width="100%" alt="A branching pipeline with one unsafe stage"></a></td>
<td valign="top">

### [CI/CD Analyzer](https://github.com/Gokul0211/cicd-analyzer)

Checks GitHub Actions and GitLab CI files for injection, loose permissions and unpinned actions. I ran it on 19 popular open-source repos and got around 880 findings, mostly unpinned actions.

</td>
</tr>
</table>

## Toolbox

<table>
<tr><td><b>Security</b></td><td><img src="./assets/icon-burpsuite.svg" width="40" height="40" alt="Burp Suite" title="Burp Suite"> <img src="./assets/icon-owasp.svg" width="40" height="40" alt="OWASP ZAP" title="OWASP ZAP"> <img src="./assets/icon-metasploit.svg" width="40" height="40" alt="Metasploit" title="Metasploit"> <img src="./assets/icon-wireshark.svg" width="40" height="40" alt="Wireshark" title="Wireshark"> <img src="./assets/icon-kalilinux.svg" width="40" height="40" alt="Kali Linux" title="Kali Linux"> <img src="./assets/icon-trivy.svg" width="40" height="40" alt="Trivy" title="Trivy"></td></tr>
<tr><td><b>Languages</b></td><td><img src="./assets/icon-python.svg" width="40" height="40" alt="Python" title="Python"> <img src="./assets/icon-typescript.svg" width="40" height="40" alt="TypeScript" title="TypeScript"> <img src="./assets/icon-javascript.svg" width="40" height="40" alt="JavaScript" title="JavaScript"> <img src="./assets/icon-c.svg" width="40" height="40" alt="C" title="C"> <img src="./assets/icon-gnubash.svg" width="40" height="40" alt="Bash" title="Bash"> <img src="./assets/icon-graphql.svg" width="40" height="40" alt="GraphQL" title="GraphQL"></td></tr>
<tr><td><b>Libraries</b></td><td><img src="./assets/icon-playwright.svg" width="40" height="40" alt="Playwright" title="Playwright"> <img src="./assets/icon-fastapi.svg" width="40" height="40" alt="FastAPI" title="FastAPI"> <img src="./assets/icon-flask.svg" width="40" height="40" alt="Flask" title="Flask"> <img src="./assets/icon-nextdotjs.svg" width="40" height="40" alt="Next.js" title="Next.js"> <img src="./assets/icon-numpy.svg" width="40" height="40" alt="NumPy" title="NumPy"> <img src="./assets/icon-pandas.svg" width="40" height="40" alt="Pandas" title="Pandas"></td></tr>
<tr><td><b>Everything else</b></td><td><img src="./assets/icon-docker.svg" width="40" height="40" alt="Docker" title="Docker"> <img src="./assets/icon-linux.svg" width="40" height="40" alt="Linux" title="Linux"> <img src="./assets/icon-amazonaws.svg" width="40" height="40" alt="AWS" title="AWS"> <img src="./assets/icon-git.svg" width="40" height="40" alt="Git" title="Git"> <img src="./assets/icon-postman.svg" width="40" height="40" alt="Postman" title="Postman"> <img src="./assets/icon-visualstudiocode.svg" width="40" height="40" alt="VS Code" title="VS Code"></td></tr>
</table>

And the ones without a nice logo: Nmap, Subfinder, httpx, Katana, FFUF, Gobuster, Dirsearch, Nuclei, SQLMap, jwt_tool, Hydra, Hashcat, John the Ripper, tcpdump, Netcat, Semgrep, Requests, SQLAlchemy.

<sub>Whatever happens, happens.</sub>
