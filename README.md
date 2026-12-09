# Eutava
#### Video Demo:  <URL HERE>
#### Description:

---
Name: Enzo Hashinokuti Xavier  
Github: [EnzoHashinokutiXavier](https://github.com/EnzoHashinokutiXavier)  
LinkedIn: [Enzo Hashinokuti Xavier](https://www.linkedin.com/in/enzo-hashinokuti-xavier-33a267365/)  
edX Account: Enzo_HX  
city: Dourados-MS (Brasil/Brazil)  

<img src="https://avatars.githubusercontent.com/u/197978282?v=4" width="100" height="100" />

---
Name: Augusto Corrêa  
Github: [Augustbr01](https://github.com/Augustbr01)  
LinkedIn: [Augusto Corrêa](https://www.linkedin.com/in/augusto-corr%C3%AAa/)  
edX Account: AugustoCorrea_  
city: Dourados-MS (Brasil/Brazil)  

<img src="https://avatars.githubusercontent.com/u/64938228?v=4" width="100" height="100" />



## Overview

O **Eutava** é um site feito para que estudantes tenham controle sobre suas quantias de faltas em seu ambiente acadêmico.   

As faltas possuem extrema importancia na vida do estudante, pois se deixar passar o limite elas podem reprovar o aluno em uma metéria independentemente de seu desempenho nas atividades e provas.
Durante a faculdade, nós (Enzo e Augusto) percebemos que não poderíamos confiar no site da faculdade para conferir quantas faltas haviamos realizados em cada matéria do curso por depender de quando os professores lançavam no sistema as faltas.
Um método de tentar lidar com esse problema é o uso de planilhas para anotar os dias que esteve presente ou não nas aulas, porém isso exige que o aluno calcule o total de faltas, quantas aulas ainda pode faltar, além de ser grande a chance de em vários dias o aluno esquecer de anotar em sua planilha. Ou seja, é um caminho desgastante com grande chance de abandono.

Sendo ambos estudantes de Engenharia de Software, nós decidimos que poderíamos construir uma solução a esse problema de fácil acesso com um site. Com os conhecimentos adiquiridos pelo CS50 trouxemos essa abordagem para construir nosso projeto final do curso, trabalhando em equipe para fortalecer nossas experiências e portifólios.
O Eutava foi planejado para facilitar o controle do aluno sobre as faltas em suas matérias de seu curso. O aluno marca se prefere que em suas matérias seja marcado automaticamente em cada dia de aula como presença ou falta, podendo mudar o registro de cada dia a qualquer momento.
O site também calcula para o aluno quantas faltas do limite ele já usou e quantas ele ainda tem disponível, para que ele possa planejar sua rotina com facilidade e não acabar excedendo o limite de faltas pela falta de controle.
 
O nome Eutava se origina de "eu tava", jeito informal de dizer "eu estava (presente)" no português brasileiro.  
A página inicial mostra as aulas de hoje permitindo o usuário marcar a presença com um clique, e a lista de matérias exibe cada uma com um status (Safe, Warning ou At risk), começando pelas que estão mais perto do limite. Assim, o aluno vê com prioridade quais matérias pedem mais atenção.

**O projeto foi realizado como trabalho final do CS50x (Harvard) dos estudantes Enzo Hashinokuti e Augusto Correa. Servindo como uma oportunidade de estudo e experimentação de novas tecnologias, além de servir como um projeto para exibir em portfólio pelo trabalho em equipe realizado durante todo o desenvolvimento.**

## Features

### Conta

- **Cadastro**: nome, email e senha. Com validação de email da biblioteca email-validator e verificação de tamanho da senha.
- **Login e logout**: as senhas são guardadas com hash Argon2 para não ficar em texto puro no banco de dados.
- **Sessão**: a sessão dura dois dias, podendo ser alterado no código o tempo de duração
- **Página de configurações**: 
  - **Trocar nome**: usuário pode trocar o nome da conta a qualquer momento
  - **Trocar email**: usuário informa novo email e confirma senha da conta para verificação de segurança
  - **Troca de senha**: pede a senha atual e a confirmação da nova senha, não aceita uma senha nova igual à atual.
  - **Exclusão de conta**: pede a senha para confirmar. Ao excluir a conta, todas as matérias, presenças e feriados do usuário também são apagados automaticamente do banco de dados pelo cascade.

### Matérias

- **Informações**: cada matéria tem nome, limite de faltas, presença padrão e período marcado por data de início e de fim.
- **My courses**: /courses contém os cards com o status, os dias da semana com aula e a barra de faltas.
- **Grade semanal**: usuário informa quantas aulas a matéria tem para cada dia da semana.
- **Editar**: tem como editar as informações da matéria com um formulário que já abre preenchido com os dados atuais.
  - **Excluir matéria**: na tela de edição é possível excluir matéria com confirmação, as grades e presenças são apagadas junto pelo cascade

### Marcação de presença

- **Página inicial**: mostra as aulas do dia. Cada matéria tem as opções:
  - **Present**: presente em todas as aulas;
  - **Partial**: escolhe quantas aulas faltou;
  - **Missed**: faltou em todas;
  - **No class**: não houve aula, o dia não conta.
- **Desfazer**: tirar a marcação do dia e volta a seguir a presença padrão da matéria.
- **Dias não marcados**: preenchidos automaticamente com a presença padrão da matéria.
- **Feriados**: Na home, num dia de feriado, só aparecem as matérias que teriam aula naquele dia.
- **Calendário mensal**: Com o calendário, dá para marcar qualquer dia do período, não só o de hoje. Dias futuros podem ser marcados como "No class" com antecedência.  
  - **Visualização**: setas < > para trocar de mês.  
  - **Dia**: 
    - **Atalhos**: opções Present / Absent / No class.  
    - **Botões - / +**: ajustar quantia de aulas dadas e as faltas no dia.  
    - **Previsão**: aviso "After saving: X of Y absences used".
    - **Resetar**: botão "Reset to default".

### Feriados e recessos

- **Data**: um feriado pode ser um período (início e fim, com a data final opcional).
- **Descrição**: texto para lembrar depois o motivo de não ter aula no dia.
- **Matérias**: todas matérias do dia não contam no registro de faltas.
- **Controle**: O código não aceita um feriado cujo intervalo se sobreponha a um já cadastrado.
- **Remover**: dá para remover os feriados criados.
- **Manage Holidays**: botão na página da matéria.


### Status e acompanhamento

- **Faltas**: cada matéria mostra quantas foram usadas e quantas sobram.
- **Status da matéria**: "Safe", "Warning" ou "At risk"
- **Listagem**: a página inicial lista todas as matérias em ordem crescente de sobra de dias de falta restantes.
- **Página de detalhes da matéria**:
  - Barra de progresso das faltas.
  - grade semanal.
  - Calendário.
  - **Histórico de presenças**: 
    - Os dias marcados que caem em feriado aparecem com o selo "Holiday".
    - As aulas canceladas mostram também o total perdido.
  

## How attendance is calculated

As faltas são contadas por aula no dia: faltar num dia com 2 aulas gasta 2 faltas do limite.  
O cálculo fica em [attendance.py](backend/app/attendance.py).

### 1. Classificação de cada dia

A função `day_info` verifica para cada dia qual tipo ele se encaixa, levando em conta o primeiro modelo atendido:

1) Fora do período da matéria: out (ignorado)
2) Cai num feriado ou recesso: holiday (0 faltas, mesmo que o dia tenha uma marcação)
3) Sem aula na grade e sem marcação: none (0 faltas)
4) Marcado como sem aula: noclass (ignorado)
5) Marcado como presente: present 
6) Marcado com faltas em todas as aulas: missed (falta pela quantia de aulas do dia)
7) Marcado com faltas em parte das aulas: partial (faltas pela quantia de aulas informadas)
8) Sem marcação, no futuro: future
9) Sem marcação, hoje: pending (0 faltas até o usuário marcar)
10) Sem marcação, no passado: segue a presença padrão 

- Se um feriado for cadastrado depois, ele cancela as aulas daquele dia mesmo que já tivessem sido marcadas.
- O dia de hoje fica `pending` e não conta como falta. A presença padrão só é aplicada quando o dia termina e continua sem marcação.
- Ao desfazer uma marcação, o registro é apagado e o dia volta para as regras 8 a 10.

### 2. Total de faltas

A função `course_stats` percorre todos os dias da matéria, da data de início à de fim, e soma as faltas dos dias do tipo present, partial e missed.   
Faltas restantes = limite - faltas usadas.

### 3. Status

| Status | Condição |
| --- | --- |
| At risk | faltas usadas >= limite |
| Warning | faltas usadas >= 75% do limite |
| Safe | abaixo de 75% do limite |

Os 75% ficam na constante `WARN_AT` podendo ser alterada diretamente no código.

## Tech stack

### Backend

- **Python 3**: linguagem principal do funcionamento do projeto.
- **Flask**: framework web escolhida para servir de base do funcionamento do site, cuidando das rotas, da sessão do usuário e das mensagens de aviso flash.
- **python-dotenv**: carrega o `DATABASE_URL` e a `SECRET_KEY` do arquivo .env, para que senhas e chaves não fiquem no código. Escolhido como solução do problema de programar em equipe com um repositório público no github.
- **calendar**: usado para montar o calendário mensal da página de detalhes da matéria. Devolve as semanas do mês já completando a primeira e a última semana com dias do mês anterior e do seguinte.

### Banco de dados

- **PostgreSQL**: guarda usuários, matérias, grade semanal, presenças e feriados. As regras de integridade ficam no próprio banco com as funções SQL:
  - `CHECK` para impedir que o número de faltas passe o número de aulas.
  - `UNIQUE` para que cada matéria tenha uma só marcação por dia.
  - `ON DELETE CASCADE` para que ao excluir a conta apague do banco todos os dados do usuário.
- **psycopg 3**: serve para conectar o Python ao Postgres. As consultas são escritas em SQL puro, com parâmetros para evitar SQL injection.

### Segurança

- **argon2-cffi**: gera o hash das senhas com Argon2id para manter a segurança dos dados não guardando as senhas em texto puro.
- **Flask-WTF**: adiciona um token CSRF a todos os formulários. 
- **email-validator**: confere se o email do cadastro tem um formato válido.

### Frontend

- **Jinja**: templates HTML gerados no servidor, com um layout base que as outras páginas herdam.
- **Bootstrap 5**: layout responsivo, componentes (barra de navegação, botões, dropdowns, barras de progresso) e as cores de status.
- **Bootstrap Icons**: ícones da interface.
- **CSS** e **JS**: estilos personalizados e pequenos scripts, sem nenhum framework de JavaScript.

### Testes

- **pytest**: testes para verificar o funcionamento correto das funções em python. Os testes do banco criam usuário e matéria de teste antes de cada teste e apagam tudo depois, então um teste não depende do outro.

## Project structure / Files

```
Eutava/
├── .env.example               # Modelo do arquivo .env
├── requirements.txt           # Lista de pacotes necessarios para rodar o projeto
├── README.md                  # Documentação do Projeto
├── backend/                    
│   ├── pytest.ini             # Configuração do pytest
│   ├── app/
│   │   ├── main.py            # Criação do App Flask, login, cadastro, conta, home e tratamento de erros
│   │   ├── routes.py          # Rotas de matérias e marcação de presenças.
│   │   ├── holidays.py        # Rotas destinadas ao controle de feriados
│   │   ├── attendance.py      # Lógica de Regras e calculos das faltas e do status
│   │   ├── models.py          # Funções com consultas SQL ao banco de dados
│   │   ├── db.py              # Conexão com o PostgreSQL e criação das tabelas
│   │   ├── schema.sql         # Estrutura das tabelas do banco de dados
│   │   ├── security.py        # Configuração de Hash e verificação das senhas Argon2
│   │   └── decorators.py      # Decorator para bloqueio dos usuários não logados
│   ├── config/
│   └── tests/
│       ├── conftest.py        # Fixtures e helpers compartilhados entre os testes
│       ├── test_attendance.py # Testes do cálculo de faltas e do status
│       ├── test_db.py         # Testes da conexão e criação das tabelas
│       ├── test_decorators.py # Testes do decorator de login
│       ├── test_holidays.py   # Testes das rotas de feriados
│       ├── test_main.py       # Testes de login, cadastro, conta e tratamento de erros
│       ├── test_models.py     # Testes das consultas SQL ao banco de dados
│       ├── test_routes.py     # Testes das rotas de matérias e presenças
│       └── test_security.py   # Testes do hash e verificação das senhas
└── frontend/
    ├── static/
    │   ├── css/style.css      # Configuração dos estilos do conteúdo
    │   └── js/script.js       # Camada de comportamento (Alternância entre modo claro e escuro)
    └── templates/
        ├── base.html          # Esqueleto HTML com head, bootstrap e tema
        ├── layout.html        # Base das páginas logadas, com sidebar e avisos
        ├── components/
        │   ├── sidebar.html   # Barra lateral de navegação
        │   └── flash.html     # Modulo de Mensagens de Aviso (flash)
        ├── login.html         # Login com email e senha
        ├── register.html      # Template de Registro de usuário
        ├── index.html         # Pagina inicial com as aulas do dia
        ├── courses.html       # Pagina Courses exibindo as matérias do usuário
        ├── new_course.html    # Criação de matéria
        ├── edit_course.html   # Template de edição dos dados da matéria
        ├── course_detail.html # Pagina de detalhes da matéria selecionada pelo usuário
        ├── holidays.html      # Pagina de Feriados cadastrados pelo usuário
        └── settings.html      # Configurações da Conta do usuário
```

- **Raiz do projeto**: Fica a configuração para rodar o projeto: o `requirements.txt` com as dependências e o `.env.example`, modelo do `.env` onde cada pessoa coloca o endereço do banco e a chave secreta.
- **`backend/`**: Todo o código Python do servidor. Os comandos `flask` e `pytest` são rodados de dentro desta pasta.
- **`backend/app/`**: O núcleo da aplicação. O `main.py` cria o app Flask e registra os blueprints de matérias (`routes.py`) e de feriados (`holidays.py`). O acesso ao banco fica separado da lógica: `models.py` e `db.py` só leem e gravam no PostgreSQL, enquanto `attendance.py` só faz o cálculo das faltas, sem depender do banco.
- **`backend/tests/`**: Os testes unitários com pytest, um arquivo para cada arquivo de `app/`. O `conftest.py` guarda os dados e funções usados por vários testes.
- **`frontend/`**: Tudo o que o navegador recebe. O Flask é configurado no `main.py` para buscar os templates e os arquivos estáticos nesta pasta.
- **`frontend/static/`**: Arquivos enviados como estão, sem passar pelo Jinja: o CSS personalizado e o JavaScript.
- **`frontend/templates/`**: As páginas HTML montadas pelo Jinja. O `base.html` é o esqueleto de todas as páginas. O `layout.html` herda dele e adiciona a sidebar e os avisos, e é usado por todas as páginas de quem está logado. As telas de login e cadastro herdam direto do `base.html`, porque não têm sidebar.
- **`frontend/templates/components/`**: Pedaços de HTML reaproveitados em várias páginas com `include`: a barra lateral e as mensagens de aviso.

## Design decisions

### Por que Python ?
Escolhemos o python por ser uma linguagem mais simples e prática para fazer projetos, outras linguagens que temos experiência seriam mais complicadas para realizar nossos objetivos
- Enzo - "Por já estar familiarizado com a linguagem python a um bom tempo e ter sido abordada no CS50 achei que seria ideal para este projeto "

### Python + Flask + Jinja : conteúdo do cs50
Escolhemos esta combinação por termos aprendido e praticado essa combinação com o curso CS50. Já utilizamos essa combinação em outros projetos após ter aprendido com o CS50 então optamos por seguir com o que aprendemos no curso.

### Bootstrap para auxiliar a estilização
Já havíamos utilizado anteriormente em outros projetos e optamos por usar neste para facilitar o processo sem ter que criar componentes do zero e deixar a estilização mais agradável visualmente com componentes prontos

### Por que PostgreSQL e não SQLite3 ?
Começamos o projeto planejando usar SQLite3 por ter aprendido no CS50, mas decidimos mudar para Postgres.

- Augusto - "SQlite não é recomendado pra escrita simultanea, acho q n é uma boa pra um projeto em produção onde teria +1 cliente" 

Já nos deparamos com este mesmo problema na realização de outro projeto, resolvemos neste outro projeto com aiosqlite, mas agora optamos por utilizar o PostgreSQL que aprendemos durante a faculdade.

### Por que feriado afeta todas as matérias ?
Inicialmente planejamos cadastrar cada feriado ligado a uma matéria mas depois decidimos alterar para um feriado afetar todas matérias do usuário. Isso porque apesar da possibilidade de um recesso de meio período poder afetar uma matéria e outra não no mesmo dia, é um caso raro que para o escopo do nosso projeto não compensa manter uma tabela de relação entre matérias e feriados. Essa decisão pode ser repensada caso o projeto for à produção com clientes reais 

### Blueprint para matérias
Escolhemos usar um Blueprint para organizar as rotas relacionadas as matérias, separando-as das rotas de autenticação e de conta do usuário.

### Blueprints separados para holidays
Ao mudar o planejamento para feriados ligados ao usuário criamos um blueprint dedicado aos holidays por não estarem ligados a cada matéria diretamente mas ao usuário

### Sobreposição de feriados
Foi decidido que cada dia teria no máximo uma descrição de feriado, para isso organizamos o código de maneira que antes de salvar verifica se o novo intervalo encosta em algum feriado já cadastrado.

### Alterar mês do calendário pela URL
O usuário deve querer ajustar os dias anteriores da matéria que foram marcados errados, para isso escolhemos utilizar setas < > como links simples, para alterar o mes visualizado pelo parâmetro `?m=AAAA-MM` da URL.

### Página de configurações
Para não criar diversas páginas de configuração para cada informação da conta, os formulários da conta ficam todos em uma única página, por isso as rotas de cada ação só aceitam POST, e o GET é a rota settings.

### Segurança na troca de email
Decidimos exigir que o usuário digite a senha da conta na hora de trocar o email para não ter risco de outra pessoa acessar o navegador logado e mudar o gmail da conta sem permissão 

### Conflitos no tempo entre verificação de emails utilizados e alteração no banco de dados
Para não haver problema de um usuário criar uma conta com mesmo email entre a consulta de conta existente e criação de conta de outro usuário, escolhemos utilizar UNIQUE no banco para garantir que não serão registrados emails iguais em usuários.

### Nome fica guardado na sessão
O nome do usuário fica salvo na sessão e a página inicial mostra esse valor. Ao trocar o nome, decidimos que a sessão deve ser atualizada junto, para o nome novo aparecer sem precisar logar de novo.

### Handlers não são usados para todas as paginas
Há paginas com formulários que devem vir já preenchidos. Para não perder as informações ao renderizar pelo handler genérico que não consegue passar dados, decidimos que o handler só abre páginas que não precisam ser montadas com informações pré-preenchidas.

### python-dotenv para variáveis de ambiente
Um problema que encontramos com frequência ao programar em equipe utilizando repositórios públicos é manter a funcionalidade e segurança das variáveis de ambiente sem que outras pessoas ao testar precisem alterar diretamente o ambiente do seu sistema. Com isso escolhemos usar a biblioteca dotenv para que o usuário só precise digitar em seu .env os dados para as variáveis de ambiente e o load_dotenv faz o resto do trabalho carregando no sistema operacional.

### Ligar banco com psycopg
Durante a faculdade aprendemos na matéria Banco de Dados a utilizar PostgreSQL com DBeaver. Para este projeto pesquisamos como conectar o banco diretamente ao python e escolhemos utilizar a biblioteca psycopg.

### Hashear senhas com argon2
Em pesquisas sobre métodos de encriptar senhas no python ficamos na escolha entre bcrypt e Argon2id. Escolhendo Argon2 por ser mais recomendado na fonte usada de base para pesquisa. (site nas fontes no final da documentação)

### Aumentar segurança com Flask-WTF
Vendo a brecha de segurança contra requisições vindas de outros sites, pensando em colocar futuramente o site em produção, escolhemos utilizar o Flask-wtf para implementar o CSRF token, incluindo em todos os formulários. Assim o servidor verifica o token em cada requisição para garantir que a requisição veio do próprio site e não de um site externo.

### Verificar com email-validator
Para garantir que ao cadastrar uma conta no site o usuário não digite outra coisa no lugar no email, utilizamos a biblioteca email-validator para validar sem precisarmos criar do zero um sistema de verificação de formato de email.

### Troca de .email para .normalized
Os autores da biblioteca avisaram que .email está deprecated e será removido em uma futura versão. Por isso mudamos aonde estava .email por .normalized que devolve o mesmo valor.

### Testes unitários com pytest
Usamos pytest para criar os testes unitários para o projeto. Não foi seguido a lógica do TDD de criar testes antes do código, mas fizemos os testes para garantir que tudo mantém funcionando corretamente ao longo do crescimento do projeto.

## How to run

### Pré-requisitos

- **Python 3**
- **PostgreSQL**
- **Git**

Se não tiver PostgreSQL instalado **[clique aqui](https://www.youtube.com/watch?v=uDQYga8Pw28/)**  
Se não tiver Git instalado **[clique aqui](https://www.youtube.com/watch?v=dyK0v3RiSm8)**

`! [Para os seguintes comando use poweshell se estiver no windows ou terminal do seu macOS / Linux]`

### 1. Clonar o repositório do github

```bash
git clone https://github.com/EnzoHashinokutiXavier/Eutava.git
cd Eutava
```

Isso irá fazer uma cópia do repositório do github em uma pasta chamada Eutava aonde você estiver com o terminal aberto. Se quiser salvar o repositório em uma pasta específica siga o caminho de pastas digitando cd + o nome da pasta antes de colar o comando.

### 2. Criar e ativar o ambiente virtual

Se estiver no Windows, cole o seguinte comando no PowerShell ainda na raiz do projeto:

```bash
python -m venv venv
venv\Scripts\Activate.ps1
```

Se estiver em um dispositivo macOS ou Linux use no terminal:

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar as dependências

O próximo comando irá instalar as biliotecas necessárias para o funcionamento do projeto:

```bash
pip install -r requirements.txt
```

### 4. Criar o banco de dados

Conecte ao PostgreSQL e crie um banco vazio:

```bash
psql -U postgres -c "CREATE DATABASE eutava;"
```

### 5. Criar o arquivo .env

Copie o `.env.example` para um arquivo novo chamado `.env` na raiz do projeto:

Windows:

```bash
copy .env.example .env
```

macOS / Linux:

```bash
cp .env.example .env
```

Depois abra o .env e preencha os dois valores:

```bash
DATABASE_URL=postgresql://postgres:SUA_SENHA_DO_POSTGRES@localhost:5432/eutava
SECRET_KEY=cole_uma_string_aleatoria_aqui
```

- Em `DATABASE_URL` troque : 
  - `SUA_SENHA_DO_POSTGRES` pela sua senha do PostgreSQL.
  - `postgres` pelo seu usuário, se for outro.
- `SECRET_KEY`: digite qualquer string longa e aleatória.

### 6. Criar as tabelas

Entre na pasta backend :

```bash
cd backend
```
Todos os comandos flask devem ser rodados de dentro da pasta backend.

```bash
flask --app app.main init-db
```

### 7. Iniciar o servidor

```bash
flask --app app.main run
```

Abra http://127.0.0.1:5000 no navegador.

### Problemas comuns

problemas que tivemos durante o desenvolvimento

- Could not import 'app.main': você não está dentro da pasta backend, rode 
  ```bash
  cd backend
  ```
- Connection refused / Connection timed out: o serviço do PostgreSQL não está rodando, ou a porta não é 5432. 
- Password authentication failed: usuário ou senha errados no DATABASE_URL. 
- 'flask' não é reconhecido: o ambiente virtual não está ativo. Veja o passo 2. 

## Testing 

`! [Antes de rodar os testes, diga os passos de 1 a 6 de "How to run"]`

- Os testes devem ser rodados na pasta `backend`.
- Os testes não apagam seus dados no banco, eles criam usuários e dados que são deletados no fim dos testes.

### How to test

Se não estiver na pasta backend cole no terminal: 
```bash
cd backend
```

Para rodar os testes cole:
```bash
pytest
```

## AI usage

Usamos IA como apoio para tirar dúvidas, revisar o código e procurar falhas. Os trechos em que ela ajudou estão marcados no código com o comentário `uso de ia`.  
IAs utilizadas : Claude (extensão do vscode) para análises e recomendações; Gerador de mensagens de commit do VS Code (GitHub Copilot).

### Segurança

- **CSRF**: em uma verificação de segurança do planejamento do projeto, a IA alertou que um site malicioso poderia fazer requisições em nome do usuário logado. Por isso usamos o token CSRF do Flask-WTF em todos os formulários.
- **Handlers globais de erro**: pedindo recomendações a IA sobre como tratar corretamente os erros, foi recomendado tratar em um só lugar os erros de conexão com o banco e os erros de CSRF, melhorando organização do código e evitando repetição desnecessária.
- **Validação de email**: ao buscarmos uma maneira de verificar que os textos digitados no campo de email tivessem realmente o formato de email, a ia nos recomendou o uso de uma biblioteca do python. verificando o formato, mas não verifica se é um endereço de email real ou ativo.

### Revisão de lógica e correção de bugs

- **Ordem das validações no cadastro**: em uma verificação se estavamos seguindo uma lógica correta no código, a IA percebeu que checar os campos vazios depois de validar o email mostraria a mensagem de erro errada.
- **Usuário que não existe mais**: a IA identificou um possível problema quando a sessão aponta para um usuário que já foi apagado, o problema já foi resolvido.
- **Funções do banco**: a IA indicou funções necessárias para o desenvolvimento do nosso projeto que ainda não tinham sido feitas, também encontrou falhas de lógica e sugeriu melhorias na lógica de funcionamento das funções já feitas.
- **Rotas**: a IA encontrou uma inconsistência que já foi corrigida.
- **Rotas da conta**: a análise do código feita pela IA identificou problemas que levaram às decisões das rotas de Settings. 
- **Validação do mês do calendário**: ao perguntarmos sobre como verificar se o usuário não tentou causar um erro alterando a URL propositalmente, a IA recomendou criar uma data "date(ano, mês, 1)" para testar se o mês vindo da URL é válido.

### Organização do código

- **Decorator login_required**: ao pedir análise do código a IA recomendou um decorator para unificar a lógica em um só lugar para evitar repetição desnecessária de código. Ela também indicou usar o `@wraps`, para mantém o nome original das rotas e evita conflitos no url_for.
- **Datas do formulário**: a IA indicou o `date.fromisoformat` para converter as datas do formulário em objetos date.
- **Montagem de um dicionário**: um trecho foi adaptado de um exemplo dado pela IA.

### Frontend

- **Formulário de edição de matéria**: perguntamos à IA como fazer os dias com aula já virem preenchidos ao abrir a página.
- **Detalhes da matéria**: a IA ajudou a planejar como ordenar o histórico de presenças exibido.
- **Modal do calendário**: ao termos dúvidas de como implementar nossa idéia, a IA auxiliou na lógica do modal que abre ao clicar num dia.
- **Configurações**: a IA ajudou na lógica de pegar as iniciais do nome para o avatar e na estrutura do modal do Bootstrap que confirma a exclusão da conta.

### Testes

- Enzo - "O meu maior uso de ia foi no planejamento e desenvolvimento dos testes por não estar tão familiarizado e precisar que os testes sejam feitos corretamente para não dar resultados errados e falsos positivos que nos fariam acreditar que o código continua funcionando corretamente quando pode haver uma falha no código do projeto e na lógica de verificação dos testes. Para alguns testes tive que pedir para IA me mostrar como fazer e adaptei a minha maneira"

- **Planejamento**: utilizei ia para me ajudar a escolher os casos que faria teste para as funções
- **Estrutura dos testes**: pedim análises e recomendações a ia para seguir as boas práticas na organização dos testes.
- **Testes unitários**: usei a IA para aprender a escrever testes unitários e organizá-los melhor.
- **Revisão**: quando terminava os testes pedia reviões do que estava certo e o que precisava ser alterado antes de realizar um commit.
- **Revisão de testes desnecessários**: pedimos à IA uma análise dos arquivos de teste para encontrar testes repetidos ou sem utilidade.
- **Dados de teste compartilhados**: ao investigar um teste que falhava, a IA recomendou definir os dados no início do arquivo. Assim, todos os testes usam os mesmos valores. Depois, com o conftest.py, esses dados passaram a ficar nele, compartilhados por todos os arquivos de teste.
- **Criação de conftest**: a IA recomendou criar o conftest.py para juntar as fixtures e helpers usados em vários arquivos de teste
- **Conflito de import**: os testes não rodavam porque o import app conflitava com a pasta app. A IA mostrou como renomear o import
- **Constantes duplicadas**: a IA identificou que as constantes de test_models.py sobraram da criação do conftest.py e que, se um email mudasse em só um arquivo, a limpeza do banco deixaria usuários de teste sobrando.

### Mensagens de commit

- **Gerador de commit**: A maioria das mensagens de commit foi gerada pelo gerador de mensagens de commit do VS Code (GitHub Copilot), a partir das alterações de cada commit. 
- Enzo - "Houve commits que eu pedi a ia exemplos de mensagem de commit para oq eu havia feito e escolhia aquilo que parecia explicar melhor para quem ler o historico de commits".
- **Conformidade**: Apesar das mensagens de commit serem geradas por IA, focamos manter a nossa essência do trabalho no conteúdo das alterações realizadas em cada commit, buscando seguir as regras sobre o uso de IA do CS50.

### Documentação

- **Revisões**: A ia foi utilizada para revisar o conteúdo do readme, identificando erros, partes faltando e dar sugestões de mudanças e ideias do que adicionar na documentação.
- **Textos provisórios**: Teve textos gerados por ia colados temporariamente para estruturar a documentação que já foram substituidos por conteúdo autoral.
- **Tradução**: A linguagem nativa dos desenvolvedores é o Português Brasileiro. Apesar de sabermos inglês, optamos por utilizar ia na tradução para o inglês da documentação e comentários, a fim de não cometer erros de tradução.

## References

Flask + Jinja:   
https://www.youtube.com/watch?v=gnkkLc8IAMI  
Flask sessions:  
https://www.youtube.com/watch?v=iIhAfX4iek0&list=PLzMcBGfZo4-n4vJJybUVV3Un_NFS5EOgX&index=5  
Responsive navbar Bootstrap5:  
https://www.youtube.com/watch?v=h5apE3E72wY&list=PLj0z0WBaTiH7jOjO7C0w2lSeuuisoiSR9  
Pytest:  
https://www.youtube.com/watch?v=EgpLj86ZHFQ  
Email validator:  
https://pypi.org/project/email-validator/  
Markdown:  
https://docs.github.com/pt/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax  
BCrypt vs Argon2id vs SHA-256:  
https://toolboxdevdesign.com.br/artigos/bcrypt-argon2-sha256-comparativo