# Job Tracker — учебный проект: общий план

> **Как кормить этот файл Claude.** В начале сессии: «Прочитай `C:\Users\ximun\job-tracker\PLAN.md`
> (после этапа 0 — `PLAN.md` в репозитории). Мы на этапе N, задача JT-xx». Claude читает раздел
> «Статус», правила работы и текущий этап, и продолжает с этого места. После сессии обновляем «Статус».

---

## Статус (обновлять после каждой сессии)

| Поле | Значение |
|---|---|
| Текущий этап | 0 — Инфраструктура работы |
| Текущая задача | 0.1 — Jira (0.2 частично: репо создан) |
| Последняя сессия | 21.12.2026 — создан GitHub-репозиторий |
| Блокеры / вопросы | — |
| Ссылки | GitHub: https://github.com/ceptor/job-tracker · Jira: _ещё нет_ · AWS: _ещё нет_ |

---

## Зачем этот проект

1. **Учебный в первую очередь.** Попробовать руками как можно больше технологий, с упором на Java backend:
   **многопоточность** и **реактивное программирование**. Всё в Kubernetes, код на GitHub, потом AWS
   через Terraform + Terragrunt.
2. **Полезный.** Трекер реально ведёт поиск работы: вакансия → реферал → отклик → письмо рефералу →
   почта (ответ/отказ) → интервью → подготовка → оффер.
3. **Рассказ для интервью.** Каждая технология появляется с причиной («что сломалось / что хотел измерить»),
   как в видео Anton Putra «Backend Architecture Explained: From One Server to AI Agents». Эти причины —
   готовые ответы на system design и behavioral.

**Анти-цели:** проект не должен остановить поиск работы (старый отчёт `toronto-jobs` работает параллельно);
не автоматизируем LinkedIn (правила LinkedIn запрещают скрипты — только ссылки и черновики); не тратим на AWS
больше бюджета (см. этап 9).

---

## Правила работы в паре (для Claude)

- **Код пишет пользователь.** Claude — наставник и тимлид: ставит задачи в Jira, объясняет, даёт ссылки на
  документацию и главы книг, отвечает на вопросы, делает **ревью PR** на GitHub, подсказывает по шагам
  (сначала намёк, потом подробнее, готовый код — только если пользователь прямо попросил).
- Каждая задача в Jira: цель, критерии готовности (DoD), что почитать, главы методички
  `C:\Users\ximun\Downloads\Preparing Java Interview.md`, оценка в часах.
- Спринт — 1 неделя. В начале спринта — планирование (выбрать задачи), в конце — демо + ретро (5 минут:
  что понял, что было трудно, какой вопрос на интервью теперь закрыт).
- После каждой темы — мини-интервью: Claude задаёт 3–5 вопросов по теме в формате методички
  (тезис → механика → trade-off → пример из своего проекта).
- Решения фиксируем в ADR (`docs/adr/NNNN-*.md`): контекст, варианты, решение, последствия.
- Секреты (AWS-ключи, Gmail OAuth, токены Jira/GitHub) — никогда в репозиторий и в чат; только
  переменные окружения / менеджер секретов. В репо — `.gitignore` и `gitleaks` в CI.

---

## Предметная область (черновик, уточняем на этапе 1)

`Company` · `Job` (вакансия из сборщика) · `Contact` (реферал/рекрутер, вручную из LinkedIn) ·
`Application` (отклик, статус: FOUND → REFERRAL_SEARCH → REFERRAL_ASKED → APPLIED → REPLIED → INTERVIEW →
OFFER / REJECTED / GHOSTED) · `Message` (черновики писем рефералу) · `EmailEvent` (из Gmail) ·
`Interview` (дата, этап, заметки, подготовка) · `PrepTopic` (главы методички под навыки вакансии).

Источник вакансий — существующий Python-сборщик `C:\Users\ximun\toronto-jobs` (сначала CSV, потом Kafka).

---

## Этапы

Оценки — ориентир при ~3–4 часах в день; правим на ретро.

### Этап 0. Инфраструктура работы (неделя 1)

- **0.1 Jira.** Jira Cloud Free, проект `JT` (Scrum), доска, эпики = этапы плана, типы: Story/Task/Bug/Spike.
  Подключить Jira к Claude Code (официальный MCP-сервер Atlassian), чтобы Claude сам заводил и двигал задачи.
- **0.2 GitHub.** Репозиторий `job-tracker` (monorepo: `backend/`, `frontend/`, `scraper-bridge/`, `infra/`,
  `docs/`), защита `main`, PR-шаблон, ветки `JT-12-short-name`, связка коммитов с Jira (ключ задачи в коммите),
  `gh` CLI. Перенести этот PLAN.md в репо. `CLAUDE.md` в репо с правилами из раздела выше.
- **0.3 AWS-аккаунт, безопасно с первого дня.** MFA на root, root не используем; IAM Identity Center
  (SSO) пользователь-админ; AWS Budgets: алерты на $10 / $30 / $50; Cost Anomaly Detection; регион
  `ca-central-1`; проверить актуальные условия Free Tier / кредитов для новых аккаунтов. `aws sso login` локально.
- **0.4 Инструменты.** JDK 21 (SDKMAN или Temurin), IntelliJ IDEA, Docker Desktop, Node LTS, kubectl, kind,
  Helm, Terraform, Terragrunt, k9s. Установить навык **Archify** для диаграмм.
- **DoD:** задача JT-1 закрыта через PR, Jira показывает связанный коммит; бюджетный алерт приходит на почту.

### Этап 1. Архитектура и дизайн (неделя 2)

- Event storming / user stories всей воронки; доменная модель; диаграммы C4 (контекст, контейнеры)
  и sequence-диаграммы через Archify.
- **Команда агентов для архитектуры:** ревью дизайна несколькими агентами с ролями (архитектор,
  SRE, security, «злой интервьюер»), каждый пишет замечания, вы принимаете/отклоняете → ADR.
- Целевая архитектура (куда придём к этапу 7) и **дорожная карта эволюции** «один сервис → много»,
  каждая новая часть — с причиной.
- ADR-0001…0005: монорепо, Java 21 + Spring Boot 3, Postgres, React + TS, стратегия тестов.
- **Методичка:** 15 Microservices, 23 Distributed systems, 32 System design.
- **Читать:** «Designing Data-Intensive Applications» (Kleppmann) — гл. 1–2; C4 model (c4model.com).

### Этап 2. Монолит MVP: Spring Boot + Postgres + React (недели 3–5)

- Backend: Spring Boot 3, Java 21, Postgres, Flyway, JPA/Hibernate, REST (OpenAPI), валидация,
  обработка ошибок (Problem Details), Spring Security (пока один пользователь).
- Импорт CSV из `toronto-jobs`; CRUD для Application/Contact/Message/Interview; переходы статусов
  как конечный автомат; история изменений.
- Frontend: React + TypeScript (Vite), доска-воронка (drag & drop), карточка вакансии, кнопки
  «найти реферала» (ссылка на LinkedIn), шаблоны писем.
- Тесты: JUnit 5, Mockito, Testcontainers (Postgres), `@DataJpaTest`, `@WebMvcTest`; GitHub Actions CI.
- **Методичка:** 9–13, 20, 22, 27 (N+1, пагинация, индексы), 29 API design.
- **Читать:** Spring Boot Reference; «Java Persistence with Hibernate» / Vlad Mihalcea, блог про N+1;
  Testcontainers docs.

### Этап 3. Многопоточность: сборщик вакансий на Java (недели 6–8)

Переписать сборщик (888 компаний, 16 типов ATS) на Java — идеальная задача на конкурентность.
- `ExecutorService` и свой `ThreadPoolExecutor` (sizing, очередь, `RejectedExecutionHandler`,
  именование потоков, graceful shutdown); `CompletableFuture` (fan-out/fan-in, таймауты, ошибки).
- Лимиты на хост (`Semaphore`), ретраи с backoff, 429 / `Retry-After`; общий rate limiter.
- **Virtual threads** (Java 21) против platform threads — замерить (JMH / свои метрики); **structured
  concurrency** (preview) — попробовать.
- Потокобезопасные структуры: `ConcurrentHashMap`, `LongAdder`, атомики; гонки и как их найти
  (jcstress — по желанию); thread dump, deadlock — воспроизвести и разобрать.
- **Методичка:** 2 ConcurrentHashMap, 7 ExecutorService, 8 CompletableFuture, 31 JVM internals.
- **Читать:** «Java Concurrency in Practice» (Goetz) — гл. 1–8; JEP 444 (virtual threads), JEP 480/505
  (structured concurrency).

### Этап 4. Реактивное программирование (недели 9–11)

- Project Reactor: `Mono`/`Flux`, операторы, schedulers, backpressure, обработка ошибок, тестирование
  (`StepVerifier`).
- Spring WebFlux + `WebClient`: реактивная версия сборщика — сравнить с этапом 3 (пропускная способность,
  память, сложность кода) → ADR «virtual threads vs reactive».
- Живая лента: Server-Sent Events / WebSocket → React-доска обновляется без перезагрузки.
- R2DBC для одного сервиса — попробовать и понять ограничения (транзакции, ORM).
- **Методичка:** 30 Event-driven, 28 Resilience.
- **Читать:** Project Reactor Reference Guide; Spring WebFlux docs; «Hands-On Reactive Programming
  in Spring 5» (Dokuka, Lozynskyi) или аналог.

### Этап 5. Почта: Gmail → автоматические статусы (недели 12–13)

- OAuth2 (Spring Security OAuth2 Client), Gmail API только на чтение; токены — в секретах.
- Получение писем (polling → потом Gmail push через Pub/Sub, по желанию), сопоставление письма с
  откликом (домен компании, название вакансии), классификация: «получили» / отказ / приглашение /
  от рекрутера — сначала правила, потом можно LLM.
- Resilience4j: retry, circuit breaker, rate limiter, bulkhead вокруг Gmail API.
- **Методичка:** 16 Circuit Breaker, 28 Resilience patterns.

### Этап 6. Kafka + Redis: события вместо прямых вызовов (недели 14–17)

- Разделить на сервисы: `job-ingest`, `tracker`, `mail-watcher`, `notifier`.
- Kafka: топики `jobs.discovered`, `emails.received`, `application.status-changed`; ключи и партиции,
  consumer groups, идемпотентный producer, exactly-once/transactions, DLQ, ретраи.
- **Transactional outbox** (своими руками, потом Debezium CDC); Schema Registry + Avro; Kafka Streams
  (статистика воронки по компаниям).
- Python-сборщик публикует вакансии в Kafka (мост) — пока Java-сборщик не заменил его.
- Redis: кэш, дедупликация писем/вакансий, distributed lock, rate limiter, idempotency keys.
- **Методичка:** 14 Kafka, 15 Microservices, 30 Event-driven, 22 Databases.
- **Читать:** «Kafka: The Definitive Guide» — гл. 3–8; Confluent docs по exactly-once; Redis docs.

### Этап 7. Docker и Kubernetes локально (недели 18–20)

- Dockerfile (multi-stage, слои, JVM в контейнере, jlink/Jib), docker compose для разработки.
- kind-кластер: Helm-чарты сервисов, Ingress, ConfigMap/Secret, probes, requests/limits, HPA, PDB.
- Операторы: Strimzi (Kafka), CloudNativePG (Postgres), Redis.
- Наблюдаемость: Micrometer → Prometheus + Grafana, OpenTelemetry → трассировки (Tempo/Jaeger), логи (Loki).
- GitOps: Argo CD; CI: сборка образов в GHCR, сканирование (Trivy), gitleaks.
- **Методичка:** 17 Docker, 18 Kubernetes, 21 CI/CD.
- **Читать:** «Kubernetes in Action» (Lukša) — избранные главы; Strimzi docs.

### Этап 8. Подготовка к интервью внутри трекера (недели 21–22)

- Для отклика в статусе INTERVIEW: подобрать главы методички под навыки вакансии, вопросы для
  mock-интервью, истории STAR из этого проекта, заметки после каждого этапа.
- По желанию: LLM-помощник (Claude API) для mock-интервью и разбора ответов.
- **Методичка:** 25 English, 33 Behavioral, 34 Чек-листы.

### Этап 9. AWS через Terraform + Terragrunt (недели 23–26)

- Terragrunt-структура `infra/live/{dev}/…` + модули: VPC, EKS, RDS Postgres, ElastiCache Redis, ECR,
  Kafka (MSK Serverless или Strimzi на EKS — сравнить цену → ADR), IAM (IRSA), Route 53 / ACM (по желанию).
- Remote state (S3 + блокировка), OIDC-доступ GitHub Actions → AWS без долгоживущих ключей.
- **Бюджет:** EKS, NAT Gateway и MSK стоят денег каждый час → поднимаем на сессию и **`terragrunt destroy`
  в конце дня**; бюджетные алерты из 0.3; перед первым `apply` — оценка стоимости (Infracost).
- **Читать:** «Terraform: Up & Running» (Brikman); Terragrunt docs; EKS Best Practices Guide.

---

## Карта: методичка → этапы

| Главы | Этап |
|---|---|
| 1–6, 19, 24 (основы Java, Streams, coding) | фоном каждую неделю, мини-интервью |
| 7, 8, 2, 31 | 3 |
| 9–13, 20, 22, 27, 29 | 2 |
| 14, 15, 30 | 6 |
| 16, 28 | 4–5 |
| 17, 18, 21 | 7 |
| 23, 32 | 1, повтор в конце |
| 25, 33, 34 | 8 и перед каждым реальным интервью |

## Журнал сессий

| Дата | Что сделали | Что дальше |
|---|---|---|
| 19.12.2026 | Составлен план | Этап 0.1 — Jira |
| 21.12.2026 | Публичный репо `ceptor/job-tracker`, защита `main` (только через PR, без force push), `.gitignore` для секретов | 0.2: структура монорепо, PR-шаблон, `CLAUDE.md`; 0.1 Jira; подгонка резюме под вакансии |
