> <p align="center">
>   <img src="https://raw.githubusercontent.com/Arifcodes11/Arifcodes11/main/dystopian_coder.gif" alt="Coder on a rooftop in a dystopian city with UFOs" width="780">
> </p>
> 
> <p align="center">
>   <img src="https://readme-typing-svg.demolab.com?font=Fira+Code&weight=700&size=30&duration=3000&pause=1200&color=FFFFFF&center=true&vCenter=true&width=760&height=60&repeat=false&lines=Hello+World%2C+I'm+Mohammed+Arif%21" alt="Hello World, I'm Mohammed Arif!"/>
> </p>
> 
> <p align="center">
>   <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=500&size=18&duration=2500&pause=1000&color=50F0FF&center=true&vCenter=true&width=760&height=34&lines=Software+Engineer;Java+%7C+Spring+Boot+%7C+Microservices+%7C+Kafka" alt="Roles"/>
> </p>
> 
> ```console
> arif@codeforge:~$ cat /etc/arif/about.conf
> [identity]
> name         = Mohammed Arif
> role         = Software Engineer
> degree       = Computer Science Engineering (graduated 2025)
> 
> [mission]
> build        = systems that survive crashes
> ship         = REST APIs and microservices
> secure       = Spring Security
> test         = JUnit + Mockito
> ```
> 
> ```console
> arif@codeforge:~$ tree /opt/stack -L 2
> /opt/stack
> ├── core/          java  spring-mvc  spring-boot  spring-security
> ├── architecture/  rest-apis  microservices
> ├── messaging/     kafka
> ├── cache/         redis
> ├── database/      mysql  nosql
> ├── cloud/         aws
> ├── tooling/       maven  junit  mockito
> └── extras/        js  ts  nodejs  express  react  cpp  go  python
>                    html  css  postgresql  mongodb  docker  git  linux
> ```
> 
> <p align="center">
>   <img src="https://raw.githubusercontent.com/Arifcodes11/Arifcodes11/main/assets/stats.svg" height="195" alt="GitHub Stats"/>
>   <img src="https://raw.githubusercontent.com/Arifcodes11/Arifcodes11/main/assets/langs.svg" height="195" alt="Most Used Languages"/>
> </p>
> 
> <p align="center">
>   <img src="https://raw.githubusercontent.com/Arifcodes11/Arifcodes11/main/assets/streak.svg" alt="GitHub Streak"/>
> </p>
> 
> <p align="center">
>   <img src="https://raw.githubusercontent.com/Arifcodes11/Arifcodes11/output/github-snake-dark.svg" alt="GitHub Contribution Snake"/>
> </p>
> 
> <p align="right">
>   <a href="https://arifcodes11.github.io"><b>&gt; ssh arif@codeforge</b></a>
> </p>
> 
> <img src="https://raw.githubusercontent.com/Arifcodes11/Arifcodes11/main/dystopian_footer.svg" width="100%" alt="End of transmission footer"/>


```text
    _    ____  ___ _____
   / \  |  _ \|_ _|  ___|
  / _ \ | |_) || || |_
 / ___ \|  _ < | ||  _|
/_/   \_\_| \_\___|_|

 :: Mohammed Arif ::                      (Software Engineer)
```

```console
arif@codeforge:~$ java -jar arif.jar

INFO  ArifApplication  : Starting ArifApplication, graduated 2025 (Computer Science Engineering)
INFO  SpringSecurity   : Filter chain ready. No drones allowed.
INFO  KafkaListener    : Subscribed to topic [new-problems]
INFO  TestRunner       : JUnit + Mockito loaded
INFO  Mission          : Build systems that survive crashes
INFO  ArifApplication  : Started. Ready to ship REST APIs and microservices.
```

### `>` Call my API <sub>(click an endpoint)</sub>

<details>
<summary><code>GET /api/arif</code> &nbsp; who is this?</summary>

```json
{
  "name": "Mohammed Arif",
  "role": "Software Engineer",
  "degree": "Computer Science Engineering",
  "graduated": 2025,
  "focus": ["Java", "Spring Boot", "Microservices", "Kafka"]
}
```

</details>

<details>
<summary><code>GET /actuator/health</code> &nbsp; what is running?</summary>

```yaml
status: UP
components:
  core:      [ java, spring-mvc, spring-boot, spring-security ]
  design:    [ rest-apis, microservices ]
  messaging: [ kafka ]
  cache:     [ redis ]
  database:  [ mysql, nosql ]
  cloud:     [ aws ]
  testing:   [ maven, junit, mockito ]
```

</details>

<details>
<summary><code>GET /api/extras</code> &nbsp; what else is in the toolbox?</summary>

```yaml
languages: [ js, ts, cpp, go, python, html, css ]
web:       [ nodejs, express, react ]
data:      [ postgresql, mongodb ]
ops:       [ docker, git, linux ]
```

</details>

<details>
<summary><code>POST /api/contact</code> &nbsp; say hello</summary>

```http
HTTP/1.1 201 Created
```

Open my portfolio: **[arifcodes11.github.io](https://arifcodes11.github.io)**

</details>

### `>` How a request travels through my stack

```mermaid
flowchart LR
    you([You]) -->|request| sec[Spring Security]
    sec --> api[REST API<br/>Spring Boot]
    api --> cache[(Redis)]
    api --> db[(MySQL)]
    api -->|event| kafka{{Kafka}}
    kafka --> svc[Microservices]
```

---

```console
arif@codeforge:~$ kill -TERM $(pgrep -f arif.jar)

INFO  Shutdown         : Commencing graceful shutdown...
INFO  KafkaListener    : Final offsets committed
INFO  RedisCache       : Cache flushed
INFO  HikariPool-1     : Shutdown completed.
INFO  Shutdown         : Graceful shutdown complete

==================== END OF TRANSMISSION ====================
$ stay_human --keep-shipping --trust-no-drone   @Arifcodes
```

<p align="center">
  <a href="#top"><kbd>&nbsp;↻ restart app&nbsp;</kbd></a>
  &nbsp;&nbsp;
  <a href="https://arifcodes11.github.io"><kbd>&nbsp;&gt; ssh arif@codeforge&nbsp;</kbd></a>
</p>
