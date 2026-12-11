# Eutava
#### Video Demo:  [Final Project Video - CS50x](https://www.youtube.com/watch?v=7M7oyE2nNZ0)
#### Description:
O **Eutava** é um site feito para que estudantes tenham controle sobre suas quantias de faltas em seu ambiente acadêmico.   

As faltas possuem extrema importância na vida do estudante, pois se deixar passar o limite elas podem reprovar o aluno em uma matéria independentemente de seu desempenho nas atividades e provas.
Durante a faculdade, nós (Enzo e Augusto) percebemos que não poderíamos confiar no site da faculdade para conferir quantas faltas havíamos tido em cada matéria do curso por depender de quando os professores lançavam no sistema as faltas.
Um método de tentar lidar com esse problema é o uso de planilhas para anotar os dias que esteve presente ou não nas aulas, porém isso exige que o aluno calcule o total de faltas, quantas aulas ainda pode faltar, além de ser grande a chance de em vários dias o aluno esquecer de anotar em sua planilha. Ou seja, é um caminho desgastante com grande chance de abandono.

Sendo ambos estudantes de Engenharia de Software, nós decidimos que poderíamos construir uma solução a esse problema de fácil acesso com um site. Com os conhecimentos adquiridos pelo CS50 trouxemos essa abordagem para construir nosso projeto final do curso, trabalhando em equipe para fortalecer nossas experiências e portfólios.
O Eutava foi planejado para facilitar o controle do aluno sobre as faltas em suas matérias de seu curso. O aluno marca se prefere que em suas matérias seja marcado automaticamente em cada dia de aula como presença ou falta, podendo mudar o registro de cada dia a qualquer momento.
O site também calcula para o aluno quantas faltas do limite ele já usou e quantas ele ainda tem disponível, para que ele possa planejar sua rotina com facilidade e não acabar excedendo o limite de faltas pela falta de controle.
 
O nome Eutava se origina de "eu tava", jeito informal de dizer "eu estava (presente)" no português brasileiro.  
A página inicial mostra as aulas de hoje, permitindo ao usuário marcar a presença com um clique, e ao lado um resumo de todas as matérias, cada uma com um status (Safe, Warning ou At risk), começando pelas que estão mais perto do limite. Assim, o aluno vê com prioridade quais matérias pedem mais atenção.

**O projeto foi realizado como trabalho final do CS50x (Harvard) dos estudantes Enzo Hashinokuti e Augusto Correa. Servindo como uma oportunidade de estudo e experimentação de novas tecnologias, além de servir como um projeto para exibir em portfólio pelo trabalho em equipe realizado durante todo o desenvolvimento.**

---

<img src="https://avatars.githubusercontent.com/u/197978282?v=4" width="100" height="100" />

Name: Enzo Hashinokuti Xavier  
Github: [EnzoHashinokutiXavier](https://github.com/EnzoHashinokutiXavier)  
LinkedIn: [Enzo Hashinokuti Xavier](https://www.linkedin.com/in/enzo-hashinokuti-xavier-33a267365/)  
edX Account: Enzo_HX  
City: Dourados-MS (Brasil/Brazil)  

---

<img src="https://avatars.githubusercontent.com/u/64938228?v=4" width="100" height="100" />

Name: Augusto Corrêa  
Github: [Augustbr01](https://github.com/Augustbr01)  
LinkedIn: [Augusto Corrêa](https://www.linkedin.com/in/augusto-corr%C3%AAa/)  
edX Account: AugustoCorrea_  
City: Dourados-MS (Brasil/Brazil)  


## Features

### Interface

- **Sidebar**: barra lateral com links para Today, Courses, Holidays e Settings, além do botão "Add Course" para criar uma matéria.
- **Cartão do usuário**: no rodapé da sidebar aparece o nome do usuário, um avatar com as iniciais do nome e o botão de logout.
- **Modo claro e escuro**: botão na sidebar para alternar o tema. A escolha fica salva no localStorage do navegador e é aplicada no head antes da página aparecer para não piscar a tela.
- **Mensagens de aviso**: depois de cada ação aparece uma mensagem flash de sucesso, erro ou informação.

### Conta

- **Cadastro**: nome, email e senha. Com validação de email da biblioteca email-validator e verificação de tamanho da senha (mínimo de 8 caracteres).
- **Email**: é salvo em letras minúsculas e normalizado no cadastro e na troca de email.
- **Login e logout**: as senhas são guardadas com hash Argon2. Se o usuário já estiver logado e abrir a página de login, volta para a página inicial com um aviso.
- **Sessão**: a sessão dura dois dias. O tempo de duração pode ser alterado em `app.permanent_session_lifetime`, no [main.py](backend/app/main.py).
- **Páginas protegidas**: só quem está logado acessa as páginas do site. Cada usuário só vê, edita e apaga as próprias matérias e feriados.
- **Sessão inválida**: se a sessão apontar para uma conta que não existe mais (por exemplo, excluída enquanto o usuário continuava logado), ela é limpa e o usuário volta para o login.
- **Página de configurações**: 
  - **Trocar nome**: usuário pode trocar o nome da conta a qualquer momento
  - **Trocar email**: usuário informa novo email e confirma senha da conta para verificação de segurança
  - **Troca de senha**: pede a senha atual e a confirmação da nova senha, não aceita uma senha nova igual à atual.
  - **Exclusão de conta**: pede a senha para confirmar. Ao excluir a conta, todas as matérias, presenças e feriados do usuário também são apagados automaticamente do banco de dados pelo cascade.

### Matérias

- **Informações**: cada matéria tem nome, limite de faltas, presença padrão e período marcado por data de início e de fim.
- **My courses**: /courses contém os cards com o status, os dias da semana com aula, a barra de faltas e quantas faltas sobram ("X left", "None left" ou "X over" quando o limite foi passado). Sem matérias cadastradas, aparece o botão "Create your first course".
- **Grade semanal**: usuário informa quantas aulas a matéria tem para cada dia da semana.
- **Validações**: o formulário exige o nome, não aceita limite de faltas negativo nem data final antes da inicial, precisa de pelo menos um dia da semana com aula e o número de aulas tem que ser positivo.
- **Editar**: tem como editar as informações da matéria com um formulário que já abre preenchido com os dados atuais.
  - **Excluir matéria**: na tela de edição é possível excluir matéria com confirmação, as grades e presenças são apagadas junto pelo cascade

### Marcação de presença

- **Página inicial**: mostra as aulas do dia. Cada matéria tem as opções:
  - **Present**: presente em todas as aulas;
  - **Partial**: escolhe quantas aulas faltou (só aparece quando a matéria tem 2 aulas ou mais no dia);
  - **Missed**: faltou em todas;
  - **No class**: não houve aula, o dia não conta.
- **Desfazer**: tira a marcação do dia e volta a seguir a presença padrão da matéria.
- **Dias não marcados**: preenchidos automaticamente com a presença padrão da matéria.
- **Período da matéria**: não é possível marcar presença em um dia fora das datas de início e fim da matéria.
- **Feriados**: Na home, num dia de feriado, só aparecem as matérias que teriam aula naquele dia.
- **Calendário mensal**: Com o calendário, dá para marcar qualquer dia do período.  
  - **Visualização**: setas < > para trocar de mês. Cada dia tem uma cor de acordo com o tipo (presente, parcial, falta, sem aula, feriado...).  
  - **Dias clicáveis**: dias de feriado, fora do período da matéria ou sem aula na grade não abrem o modal.
  - **Dias futuros**: podem ser marcados como "No class" com antecedência.
  - **Dia**: 
    - **Situação**: o modal mostra se o dia já foi marcado, se não foi marcado e está contando pela presença padrão ("Not logged — counted as present/absent"), se é hoje e ainda não foi marcado ou se é um dia futuro.
    - **Atalhos**: opções Present / Absent / No class.  
    - **Botões - / +**: ajustar quantia de aulas dadas e as faltas no dia.  
    - **Previsão**: aviso "After saving: X of Y absences used", que fica vermelho quando passa do limite.
    - **Resetar**: botão "Reset to default", que só aparece quando o dia tem uma marcação salva.

### Feriados e recessos

- **Página Holidays**: formulário de cadastro e lista dos feriados do usuário. Acessada pela sidebar ou pelo botão "Manage Holidays" na página da matéria.
- **Data**: um feriado pode ser um período (início e fim, com a data final opcional). Sem data final, vale só para um dia. Na lista, um feriado de um dia mostra a data e o dia da semana, e um recesso mostra o intervalo e quantos dias dura.
- **Descrição**: texto para lembrar depois o motivo de não ter aula no dia.
- **Matérias**: todas matérias do dia não contam no registro de faltas.
- **Controle**: O código não aceita um feriado cujo intervalo se sobreponha a um já cadastrado.
- **Remover**: dá para remover os feriados criados.


### Status e acompanhamento

- **Faltas**: cada matéria mostra quantas foram usadas e quantas sobram.
- **Status da matéria**: "Safe", "Warning" ou "At risk"
- **Listagem**: o resumo da página inicial lista todas as matérias em ordem crescente de faltas restantes, começando pelas mais perto do limite. Na página Courses os cards aparecem em ordem alfabética.
- **Página de detalhes da matéria**:
  - Barra de progresso das faltas, com a mensagem "X absences left", "No absences left" ou "Limit exceeded by X".
  - Grade semanal com o total de aulas por semana.
  - Calendário.
  - **Aulas canceladas por feriados**: lista os dias de aula da matéria que caem em feriado, com o motivo, quantas aulas foram canceladas em cada dia e o total perdido.
  - **Histórico de presenças**: 
    - Os dias marcados aparecem do mais recente para o mais antigo, com o selo Present, Partial, Missed ou No class.
    - Os dias marcados que caem em feriado aparecem com o selo "Holiday".
  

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

Os 75% ficam na constante `WARN_AT`, no [routes.py](backend/app/routes.py), e podem ser alterados diretamente lá.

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
├── .gitignore                 # Arquivos que o Git ignora 
├── requirements.txt           # Lista de pacotes necessários para rodar o projeto
├── README.md                  # Documentação do Projeto
├── backend/                    
│   ├── pytest.ini             # Configuração do pytest
│   ├── app/
│   │   ├── __init__.py        # Arquivo para o Python reconhecer app como pacote
│   │   ├── main.py            # Criação do App Flask, login, cadastro, conta, home e tratamento de erros
│   │   ├── routes.py          # Rotas de matérias e marcação de presenças
│   │   ├── holidays.py        # Rotas destinadas ao controle de feriados
│   │   ├── attendance.py      # Lógica de Regras e cálculos das faltas e do status
│   │   ├── models.py          # Funções com consultas SQL ao banco de dados
│   │   ├── db.py              # Conexão com o PostgreSQL e criação das tabelas
│   │   ├── schema.sql         # Estrutura das tabelas do banco de dados
│   │   ├── security.py        # Configuração de Hash e verificação das senhas Argon2
│   │   └── decorators.py      # Decorator para bloqueio dos usuários não logados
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
        │   └── flash.html     # Módulo de Mensagens de Aviso (flash)
        ├── login.html         # Login com email e senha
        ├── register.html      # Template de Registro de usuário
        ├── index.html         # Página inicial com as aulas do dia
        ├── courses.html       # Página Courses exibindo as matérias do usuário
        ├── new_course.html    # Criação de matéria
        ├── edit_course.html   # Template de edição dos dados da matéria
        ├── course_detail.html # Página de detalhes da matéria selecionada pelo usuário
        ├── holidays.html      # Página de Feriados cadastrados pelo usuário
        └── settings.html      # Configurações da Conta do usuário
```

### Pastas
- **Raiz do projeto**: Fica a configuração para rodar o projeto: o `requirements.txt` com as dependências e o `.env.example`, modelo do `.env` onde cada pessoa coloca o endereço do banco e a chave secreta.
- **`backend/`**: Todo o código Python do servidor. Os comandos `flask` e `pytest` são rodados de dentro desta pasta.
- **`backend/app/`**: O núcleo da aplicação. O `main.py` cria o app Flask e registra os blueprints de matérias (`routes.py`) e de feriados (`holidays.py`). O acesso ao banco fica separado da lógica: `models.py` e `db.py` só leem e gravam no PostgreSQL, enquanto `attendance.py` só faz o cálculo das faltas, sem depender do banco.
- **`backend/tests/`**: Os testes unitários com pytest, um arquivo para cada arquivo de `app/`. O `conftest.py` guarda os dados e funções usados por vários testes.
- **`frontend/`**: Tudo o que o navegador recebe. O Flask é configurado no `main.py` para buscar os templates e os arquivos estáticos nesta pasta.
- **`frontend/static/`**: Arquivos enviados como estão, sem passar pelo Jinja: o CSS personalizado e o JavaScript.
- **`frontend/templates/`**: As páginas HTML montadas pelo Jinja. O `base.html` é o esqueleto de todas as páginas. O `layout.html` herda dele e adiciona a sidebar e os avisos, e é usado por todas as páginas de quem está logado. As telas de login e cadastro herdam direto do `base.html`, porque não têm sidebar.
- **`frontend/templates/components/`**: Pedaços de HTML reaproveitados em várias páginas com `include`: a barra lateral e as mensagens de aviso.

### Arquivos Principais

**Backend**

- `__init__.py`: Não há código, mas precisa existir. Arquivo necessário para Python reconhecer diretório como pacote.

- `attendance.py`:
  - class Course: definição da classe para os cursos 
  - holiday_desc( ): retorna a descrição do feriado se o dia for feriado
  - day_info( ): retorna informações sobre o dia
  - course_stats( ): retorna estatísticas da matéria
  - holiday_classes( ): retorna lista de dias com aulas canceladas
  - parse_month( ): transforma texto da URL em ano e mês
  - format_month( ): inverso de parse_month
  - shift_month( ): passar mês exibido para o próximo ou anterior
  - month_grid( ): monta o calendário de um mês

- `db.py`:
  - load_dotenv( ): carrega variáveis de ambiente do .env para o ambiente do sistema operacional
  - get_connection( ): retorna conexão com o banco de dados
  - init_db( ): inicializa o banco de dados com o esquema de schema.sql

- `decorators.py`:
  - login_required( ): decorator que redireciona se não estiver logado

- `holidays.py`:
  - Blueprint( ): feriados ganham blueprint separado por não serem ligados a uma matéria
  - list_holidays( ): lista feriados e exibe formulário de cadastro
  - show_form_error( ): exibe de novo feriados com mensagem de erro
  - create_holiday( ): cadastra feriado
  - remove_holiday( ): remove feriado

- `main.py`:
  - load_dotenv( ): carrega variáveis de ambiente do .env para o ambiente do sistema operacional
  - Flask( ): inicializa app Flask
  - .register_blueprint( ): registra rotas das matérias e holidays
  - CSRFProtect( ): exige token válido em todo POST/PUT/PATCH/DELETE
  - init_db_command( ): inicializa banco com init_db()
  - handle_db_error( ): handler que re-renderiza a página quando falha conexão com o banco
  - handle_csrf_error( ): handler que com token inválido volta para o formulário
  - home( ): carrega página inicial
  - login( ): formulário para login em GET e envio em POST
  - register( ): GET mostra o formulário e POST cria usuário
  - change_password( ): valida e atualiza senha do usuário
  - settings( ): mostra nome e email atuais e os formulários da conta
  - change_name( ): valida e atualiza nome do usuário
  - change_email( ): valida e atualiza email do usuário
  - delete_account( ): confirma com a senha e apaga o usuário
  - logout( ): limpa sessão

- `models.py`:
  - user_exists( ): verificar se usuário existe (para testes)
  - email_exists( ): verificar se email já está cadastrado (para testes)
  - create_user( ): criar usuário
  - get_user( ): pegar id do usuário, nome e hash da senha pelo email
  - get_user_hash( ): pegar hash por id 
  - update_user_hash( ): atualizar hash do usuário pelo id
  - get_user_info( ): pegar nome e email pelo id
  - update_user_name( ): atualizar nome do usuário pelo id
  - update_user_email( ): atualizar email do usuário pelo id
  - delete_user( ): deletar usuário pelo id
  - create_course( ): cria matéria no banco
  - get_courses( ): lista as matérias do usuário
  - get_course( ): lista os dados de uma matéria
  - get_schedule( ): lista os dias da semana em que tem aula da matéria
  - set_attendance( ): registra/atualiza registro de presença em um dia
  - get_attendances( ): captura um attendance através do course_id
  - delete_attendance( ): deleta o attendance usando course_id e date
  - add_holiday( ): cria e preenche novo holiday
  - get_holidays( ): busca holiday por id do usuário
  - delete_holiday( ): deleta holiday por id do usuário e id do holiday
  - holiday_overlaps( ): verifica se data é coberta por feriado
  - update_course( ): atualiza dados de curso
  - delete_course( ): deleta curso pelo id do curso e do usuário
  - update_schedule( ): deletando schedule antigo e inserindo o novo
  - build_course( ): constrói e retorna objeto com dados do curso

- `routes.py`:
  - Blueprint( ): definição de blueprint para as páginas das matérias
  - list_courses( ): listar matérias, com o status vindo de course_stats
  - new_course( ): formulário para criar matéria
  - course_detail( ): detalhe da matéria, com um calendário que usa day_info para cada dia
  - edit_course( ): editar matéria já criada
  - remove_course( ): remove a matéria e os attendance caem junto pelo DELETE CASCADE
  - back( ): função auxiliar que define para onde voltar depois de salvar presença
  - mark_attendance( ): marcar presença ou falta num dia

- `security.py`:
  - PasswordHasher( ): classe da biblioteca argon2 com métodos para gerar e verificar hashes de senha
  - hash_password( ): gera o hash pra senha
  - verify_password( ): verifica a senha se o hash bate

- `schema.sql`: SQL que define as tabelas para criação do banco de dados


**Frontend**

- `base.html`: Template base de onde partem as páginas da aplicação web, responsável pela primeira camada de template que define a estrutura HTML, importa o framework bootstrap, os ícones, a fonte de texto, script de aplicação do tema salvo anteriormente e disponibiliza blocos para serem preenchidos pelos outros templates.

- `course_detail.html`: Exibe os detalhes da matéria selecionada, com atalhos para editá-la e gerenciar os feriados. Mostra:
  - o total de faltas em relação ao limite definido pelo usuário, com um marcador de nível de risco;
  - os dias da semana com aula e a quantidade de aulas em cada um;
  - as aulas canceladas por feriados cadastrados;
  - um calendário interativo para marcar presenças e faltas em dias passados e futuros;
  - o histórico de registros de presença da matéria.

- `courses.html`: Exibe em cards as matérias cadastradas pelo usuário, mostrando de forma resumida o nível de risco, a quantidade de faltas usadas e restantes e os dias da semana com aula. Cada card leva aos detalhes da matéria. Caso não houver nenhuma matéria cadastrada, exibe um botão que convida a cadastrar.

- `edit_course.html`: Formulário preenchido com os dados atuais da matéria, onde o usuário pode alterar o nome, as datas de início e fim, os dias da semana com a quantidade de aulas, o limite de faltas e como contam os dias não registrados (presença ou falta). Também permite excluir a matéria, com uma confirmação antes, pois os registros de presença são apagados juntos.

- `holidays.html`: Reúne em seções diferentes o cadastro e a listagem dos feriados do usuário, que valem para todas as matérias. O usuário informa a descrição, a data de início e, opcionalmente, a de fim para o caso de um período de feriado ou recesso.  Não é possível cadastrar feriados em dias que já tenham outro. 

- `index.html`: A página inicial com a data, uma saudação ao usuário e as aulas do dia, onde ele pode marcar presença, falta, falta parcial quando há mais de uma aula, ou que não houve aula, além de desfazer quando ele quiser. Ao lado um resumo de todas as matérias mostrando o nível de risco e as faltas restantes.

- `layout.html`: Segunda camada de template, que estende ao base.html e define a estrutura das páginas internas do app, como a barra lateral de navegação, a área de mensagens de aviso do flask e o bloco main_content, preenchido por cada página em seu template.

- `login.html`: Tela de entrada da aplicação que estende direto o base.html, com um formulário de email e senha. Exibe mensagens de aviso, como campos não preenchidos e oferece um link para criar uma conta caso o usuário não tenha.

- `register.html`: Tela de criação de conta, que estende direto o base.html, com um formulário de nome completo, email e senha com mínimo de 8 caracteres. Exibe mensagens de aviso, como campos não preenchidos, email inválido ou já cadastrado e quando a senha é curta, mantém o nome e o email digitados em caso de erro e oferece um link para quem já tem conta.

- `new_course.html`: Formulário de cadastro de matéria, onde o usuário informa o nome, as datas de início e fim, os dias da semana com a quantidade de aulas, o limite de faltas e como contam os dias não registrados. Os campos de quantidade de aulas aparecem apenas os dias da semana selecionados.

- `settings.html`: Página de configurações da conta, onde o usuário vê um avatar com suas iniciais e pode alterar o nome, email e senha em formulários separados. A troca de email e a de senha exigem a senha atual. Também permite a exclusão da conta, com uma confirmação por senha.

- `sidebar.html`: Componente da barra lateral para navegação das páginas internas, incluído pelo layout.html, com o logo, menu de navegação e na parte inferior um botão de adicionar matéria. No rodapé ficam o botão de tema onde pode alterar entre claro e escuro, o nome e as iniciais do usuário e o botão de deslogar. Em telas mobile, vira uma barra no topo da página.

- `flash.html`: Componente que exibe as mensagens de aviso da aplicação, como erros, confirmações e informações, com a cor de cada alerta definida pela categoria de mensagem. É incluído pelo layout, login e register.html.

- `style.css`: Arquivo de estilização própria do app, que complementa o bootstrap definindo cores do projeto e do tema escuro, o visual da barra lateral, dos cards, das listas, do calendário, dos formulários e das janelas de confirmação, além da adaptação para telas pequenas mobile, em que a barra lateral passa para o topo da página.

- `script.js`: Script que controla o tema claro/escuro do app. Ao clicar no botão da barra lateral, alterna o tema, salva a escolha no localStorage do navegador e atualiza o ícone e o texto no botão. A aplicação do tema salvo ao carregar a página é feita no base.html.

## Design decisions

### Por que Python ?
Escolhemos o python por ser uma linguagem mais simples e prática para fazer projetos, outras linguagens que temos experiência seriam mais complicadas para realizar nossos objetivos.
- Enzo - "Por já estar familiarizado com a linguagem python há um bom tempo e ter sido abordada no CS50 achei que seria ideal para este projeto "

### Python + Flask + Jinja : conteúdo do cs50
Escolhemos esta combinação por termos aprendido e praticado essa combinação com o curso CS50. Já utilizamos essa combinação em outros projetos após ter aprendido com o CS50 então optamos por seguir com o que aprendemos no curso.

### Bootstrap para auxiliar a estilização

Já havíamos utilizado anteriormente em outros projetos e optamos por usar neste para facilitar o processo sem ter que criar componentes do zero e deixar a estilização mais agradável visualmente com componentes prontos

- Augusto - "O Bootstrap me ajudou a montar as telas com um visual mais consistente e que se adaptam ao celular, sem criar cada componente do zero. Complementei com o style.css para ajustar alguns detalhes que faziam parte da identidade do projeto."

### Por que PostgreSQL e não SQLite3 ?
Começamos o projeto planejando usar SQLite3 por ter aprendido no CS50, mas decidimos mudar para Postgres.

- Augusto - "O SQLite permite apenas uma escrita por vez no banco inteiro, então, com vários usuários salvando ao mesmo tempo, as gravações entram em fila e podem falhar. Para o tamanho atual daria conta, mas pensando em colocar o projeto em produção, o PostgreSQL lida melhor com escritas simultâneas." 

Já nos deparamos com este mesmo problema na realização de outro projeto, resolvemos neste outro projeto com aiosqlite, mas agora optamos por utilizar o PostgreSQL que aprendemos durante a faculdade.

### Por que feriado afeta todas as matérias ?
Inicialmente planejamos cadastrar cada feriado ligado a uma matéria mas depois decidimos alterar para um feriado afetar todas matérias do usuário. Isso porque apesar da possibilidade de um recesso de meio período poder afetar uma matéria e outra não no mesmo dia, é um caso raro que para o escopo do nosso projeto não compensa manter uma tabela de relação entre matérias e feriados. Essa decisão pode ser repensada caso o projeto for à produção com clientes reais 

### Blueprint para matérias
Escolhemos usar um Blueprint para organizar as rotas relacionadas as matérias, separando-as das rotas de autenticação e de conta do usuário.

### Blueprints separados para holidays
Ao mudar o planejamento para feriados ligados ao usuário criamos um blueprint dedicado aos holidays por não estarem ligados a cada matéria diretamente mas ao usuário

### Sobreposição de feriados
Foi decidido que cada dia teria no máximo uma descrição de feriado, para isso organizamos o código de maneira que antes de salvar verifica se o novo intervalo sobrepõe algum feriado já cadastrado.

### Alterar mês do calendário pela URL
O usuário pode querer ajustar os dias anteriores da matéria que foram marcados errados, para isso escolhemos utilizar setas < > como links simples, para alterar o mês visualizado pelo parâmetro `?m=AAAA-MM` da URL.

### Página de configurações
Para não criar diversas páginas de configuração para cada informação da conta, os formulários da conta ficam todos em uma única página, por isso as rotas de cada ação só aceitam POST, e o GET é a rota settings.
Se um dos formulários tiver erro, o site recarrega a página de configurações com a mensagem de erro. Escolhemos assim para que o navegador não envie de novo o formulário com as senhas se apertar F5.

### Segurança na troca de email
Decidimos exigir que o usuário digite a senha da conta na hora de trocar o email para não ter risco de outra pessoa acessar o navegador logado e mudar o email da conta sem permissão 

### Conflitos no tempo entre verificação de emails utilizados e alteração no banco de dados
Para não haver problema de um usuário criar uma conta com mesmo email entre a consulta de conta existente e criação de conta de outro usuário, escolhemos utilizar UNIQUE no banco para garantir que não serão registrados emails iguais em usuários.

### Nome fica guardado na sessão
O nome do usuário fica salvo na sessão e a página inicial mostra esse valor. Ao trocar o nome, decidimos que a sessão deve ser atualizada junto, para o nome novo aparecer sem precisar logar de novo.

### Handlers não são usados para todas as páginas
Há páginas com formulários que devem vir já preenchidos. Para não perder as informações ao renderizar pelo handler genérico que não consegue passar dados, decidimos que o handler só abre páginas que não precisam ser montadas com informações pré-preenchidas.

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
Os autores da biblioteca avisaram que .email está deprecated e será removido em uma futura versão. Por isso mudamos onde estava .email por .normalized que devolve o mesmo valor.

### Testes unitários com pytest
Usamos pytest para criar os testes unitários para o projeto. Não foi seguido a lógica do TDD de criar testes antes do código, mas fizemos os testes para garantir que tudo mantém funcionando corretamente ao longo do crescimento do projeto.

### Testes com o banco de verdade
Escolhemos utilizar o mesmo banco de dados do site para os testes. Os testes não interferem no que já está no banco, apenas criam, alteram e deletam usuários de teste. Para não dar erro desligamos o token CSRF durante os testes e religamos ao concluir. Os avisos de erro do banco e do CSRF foram testados manualmente desligando o banco.

### Presença padrão
O maior problema que se tem ao registrar sua presença em uma planilha é esquecer de marcar se foi ou não em um dia. Por isso no projeto decidimos deixar uma predefinição para marcar automaticamente presença ou falta de acordo com a preferência do usuário.

### Falta contada por aula, não por dia
Inicialmente iríamos fazer o projeto para marcar as faltas por dia, mas percebemos que seria falho e marcamos por quantia de aula no dia, já que dependendo da faculdade tem dias com diferentes quantias de aulas por matéria, além do aluno poder estar presente em uma aula e decidir faltar em outra. 

### O dia de hoje não conta como falta
Se o usuário não marcar se esteve presente no dia, o dia fica pendente e só no próximo dia muda para a marcação padrão para não ocorrer de antes mesmo de acontecer a aula no dia já ficar registrado como presença ou falta pelo preenchimento automático

### Feriado vale mais que a marcação
Havia um conflito de marcar falta em feriado quando o feriado era registrado depois de marcar como falta. Para resolver isso optamos por feriado anular qualquer marcação do dia, pois em um feriado não se deve registrar faltas.

### Faltas calculadas na hora
O total de faltas não fica salvo no banco mas é calculado toda vez que a página abre, para que o número continue certo quando o aluno muda a grade, cadastra um feriado ou troca a presença padrão.

### Cálculo separado do banco
attendance.py só faz contas e não acessa o banco. Escolhemos assim para deixar o código mais organizado e permitir testar o cálculo das faltas sem precisar do PostgreSQL rodando.

### SQL escrito à mão
Escrevemos as consultas direto em SQL, como aprendemos no CS50 e na matéria de Banco de Dados, sem usar um ORM.

### Regras no banco e no Python
As regras importantes como "faltas não podem passar do número de aulas" são verificadas duas vezes. O Python verifica para mostrar a mensagem ao usuário e o banco verifica novamente para garantir que não salve nenhum dado errado.

### Uma marcação por dia
Para não dar conflito de duas marcações no mesmo dia, se tentar salvar novamente um registro só é atualizado o já existente.

### Diferença entre "No class" e "Desfazer"
"No class" é salvo como um dia com 0 aulas, então o dia não entra na conta. Enquanto "Desfazer" apaga a marcação do banco e o dia volta a seguir a presença padrão.

### Editar a grade semanal
Para não precisar comparar dia por dia o que mudou ao editar a grade, escolhemos só substituir a antiga pela nova ao editar.

### Cada usuário só acessa os próprios dados
Pela segurança, toda busca no banco filtra pelo usuário logado. Se alguém tentar abrir a matéria de outra pessoa mudando o número na URL, o site só responde "Course not found".

### Mensagem de erro genérica no login
Quando o login falha optamos por aparecer "Invalid email or password" sem dizer se o erro foi no email ou na senha. 

### Email sempre em letras minúsculas
O email é salvo em minúsculas no cadastro e na troca de email. Então digitar um email com CAPS daria no mesmo resultado que tudo minúsculo.

### O email não é conferido na internet
O email-validator consegue consultar a internet para ver se o domínio do email existe. Escolhemos não implementar isso no momento pois, sem internet (testando localmente) ou se a consulta falhar (problema de terceiros e não do nosso projeto), um email válido seria recusado no cadastro.

### Voltar para o mesmo mês do calendário
Quando o aluno salva um dia pelo calendário, o site volta para o mesmo mês que ele estava vendo, para não ser redirecionado para o início toda vez que alterasse o registro.

### Marcar "No class" antes do dia
Dias futuros podem ser clicados no calendário para marcar "No class" com antecedência, pensando em dias que professores avisam que não terá aula.

### Limite de anos no calendário
O mês na URL só aceita anos entre 1900 e 2100, porque anos muito distantes quebraram o calendário durante os testes. Sabemos que não é preciso essa extensão até 1900, só deixamos por estar dentro do que o sistema suporta.

### Limitações conhecidas
Pontos que aceitamos para o tamanho deste projeto, mas que mudariam se o site for para produção:
- **Feriados no mesmo dia**: só o python tem uma camada de proteção contra salvar feriados no mesmo dia, o banco não. Em caso improvável poderia registrar ao mesmo tempo dois feriados no mesmo dia, o que não deve impactar no funcionamento.
- **Data de hoje**: o "hoje" vem do relógio do servidor. Se o servidor estiver em outro fuso horário, o dia pode virar num horário diferente do aluno. Optamos por manter assim pois mesmo se o dia do servidor virar antes do dispositivo do usuário, o usuário ainda pode alterar o registro feito automaticamente.
- **Mudanças nas tabelas**: o comando `init-db` só cria as tabelas que ainda não existem, se uma tabela mudar é preciso recriar o banco. Deixamos assim porque não pretendemos alterar as tabelas do banco.

## How to run

### Pré-requisitos

- **Python 3**
- **PostgreSQL**
- **Git**

Se não tiver PostgreSQL instalado **[clique aqui](https://www.youtube.com/watch?v=uDQYga8Pw28)**  
Se não tiver Git instalado **[clique aqui](https://www.youtube.com/watch?v=dyK0v3RiSm8)**

`! [Para os seguintes comandos use PowerShell se estiver no windows ou terminal do seu macOS / Linux]`

### 1. Clonar o repositório do github

```bash
git clone https://github.com/EnzoHashinokutiXavier/Eutava.git
cd Eutava
```

Isso irá fazer uma cópia do repositório do github em uma pasta chamada Eutava onde você estiver com o terminal aberto. Se quiser salvar o repositório em uma pasta específica siga o caminho de pastas digitando cd + o nome da pasta antes de colar o comando.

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

O próximo comando irá instalar as bibliotecas necessárias para o funcionamento do projeto:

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

`! [Antes de rodar os testes, siga os passos de 1 a 6 de "How to run"]`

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

Usamos IA como apoio para tirar dúvidas, revisar o código e procurar falhas. Os trechos em que ela ajudou estão marcados no código com o comentário `AI usage` no backend e `uso de ia` no frontend.  
IAs utilizadas : Claude (extensão do vscode) para análises e recomendações; Gerador de mensagens de commit do VS Code (GitHub Copilot).

### Segurança

- **CSRF**: em uma verificação de segurança do planejamento do projeto, a IA alertou que um site malicioso poderia fazer requisições em nome do usuário logado. Por isso usamos o token CSRF do Flask-WTF em todos os formulários.
- **Handlers globais de erro**: pedindo recomendações a IA sobre como tratar corretamente os erros, foi recomendado tratar em um só lugar os erros de conexão com o banco e os erros de CSRF, melhorando organização do código e evitando repetição desnecessária.
- **Validação de email**: ao buscarmos uma maneira de verificar que os textos digitados no campo de email tivessem realmente o formato de email, a IA nos recomendou o uso de uma biblioteca do Python, que verifica o formato, mas não verifica se é um endereço de email real ou ativo.
- **Limpar a sessão no login**: a IA recomendou limpar a sessão antes de logar, para proteger contra o ataque "session fixation".
- **Registro de erros do banco**: a IA sugeriu a linha que salva os detalhes de um erro do banco no log do servidor, sem mostrar esses detalhes para o usuário.

### Revisão de lógica e correção de bugs

- **Ordem das validações no cadastro**: em uma verificação se estávamos seguindo uma lógica correta no código, a IA percebeu que checar os campos vazios depois de validar o email mostraria a mensagem de erro errada.
- **Usuário que não existe mais**: a IA identificou um possível problema quando a sessão aponta para um usuário que já foi apagado, o problema já foi resolvido.
- **Funções do banco**: a IA indicou funções necessárias para o desenvolvimento do nosso projeto que ainda não tinham sido feitas, também encontrou falhas de lógica e sugeriu melhorias na lógica de funcionamento das funções já feitas.
- **Rotas**: a IA encontrou uma inconsistência que já foi corrigida.
- **Rotas da conta**: a análise do código feita pela IA identificou problemas que levaram às decisões das rotas de Settings. 
- **Validação do mês do calendário**: ao perguntarmos sobre como verificar se o usuário não tentou causar um erro alterando a URL propositalmente, a IA recomendou criar uma data "date(ano, mês, 1)" para testar se o mês vindo da URL é válido.
- **Marcar o mesmo dia de novo**: a IA indicou o comando `ON CONFLICT` do SQL para atualizar a marcação que já existe, em vez de criar outra.

### Organização do código

- **Decorator login_required**: ao pedir análise do código a IA recomendou um decorator para unificar a lógica em um só lugar para evitar repetição desnecessária de código. Ela também indicou usar o `@wraps`, para manter o nome original das rotas e evitar conflitos no url_for.
- **Datas do formulário**: a IA indicou o `date.fromisoformat` para converter as datas do formulário em objetos date.
- **Montagem de dicionários**: dois trechos foram adaptados de exemplos dados pela IA sendo eles a grade semanal em routes.py e o dicionário de presenças em models.py.
- **Listas e dicionários da matéria**: a IA recomendou o `default_factory` para que cada matéria tenha suas próprias listas e dicionários, sem dividir os mesmos com outras matérias.
- **Ordenar as matérias**: o uso do `lambda` para ordenar as matérias pelas faltas restantes foi adaptado de um exemplo da IA.
- **Erros no formulário de feriados**: a IA sugeriu criar a função `show_form_error` para não repetir o mesmo código em cada mensagem de erro.

### Frontend

- Augusto - "Recorri à IA para relembrar conceitos, tirar dúvidas de implementação e auxiliar na lógica de alguns trechos, adaptando as respostas ao nosso projeto."

- **Formulário de edição de matéria**: perguntamos à IA como fazer os dias com aula já virem preenchidos ao abrir a página.
- **Detalhes da matéria**: a IA ajudou a planejar como ordenar o histórico de presenças exibido.
- **Modal do calendário**: ao termos dúvidas de como implementar nossa ideia, a IA auxiliou na lógica do modal que abre ao clicar num dia.
- **Configurações**: a IA ajudou na lógica de pegar as iniciais do nome para o avatar e na estrutura do modal do Bootstrap que confirma a exclusão da conta.

### Testes

- Enzo - "O meu maior uso de IA foi no planejamento e desenvolvimento dos testes por não estar tão familiarizado e precisar que os testes sejam feitos corretamente para não dar resultados errados e falsos positivos que nos fariam acreditar que o código continua funcionando corretamente quando pode haver uma falha no código do projeto e na lógica de verificação dos testes. Para alguns testes tive que pedir para IA me mostrar como fazer e adaptei a minha maneira"

- **Planejamento**: utilizei IA para me ajudar a escolher os casos que faria teste para as funções
- **Estrutura dos testes**: pedi análises e recomendações à IA para seguir as boas práticas na organização dos testes.
- **Testes unitários**: usei a IA para aprender a escrever testes unitários e organizá-los melhor.
- **Revisão**: quando terminava os testes pedia revisões do que estava certo e o que precisava ser alterado antes de realizar um commit.
- **Revisão de testes desnecessários**: pedimos à IA uma análise dos arquivos de teste para encontrar testes repetidos ou sem utilidade.
- **Dados de teste compartilhados**: ao investigar um teste que falhava, a IA recomendou definir os dados no início do arquivo. Assim, todos os testes usam os mesmos valores. Depois, com o conftest.py, esses dados passaram a ficar nele, compartilhados por todos os arquivos de teste.
- **Criação de conftest**: a IA recomendou criar o conftest.py para juntar as fixtures e helpers usados em vários arquivos de teste
- **Conflito de import**: os testes não rodavam porque o import app conflitava com a pasta app. A IA mostrou como renomear o import
- **Constantes duplicadas**: a IA identificou que as constantes de test_models.py sobraram da criação do conftest.py e que, se um email mudasse em só um arquivo, a limpeza do banco deixaria usuários de teste sobrando.
- **Teste das tabelas**: a IA sugeriu usar `information_schema.tables` para verificar se as tabelas foram criadas.
- **Teste que passava por coincidência**: a IA percebeu que um teste de email em test_main.py só passava porque o valor da constante era igual ao texto esperado. Se a constante mudar o teste quebra.
- **Dados que vazavam entre testes**: a IA sugeriu criar o dicionário dentro da função de teste, para um teste não alterar os dados de outro.

### Mensagens de commit

- **Gerador de commit**: A maioria das mensagens de commit foi gerada pelo gerador de mensagens de commit do VS Code (GitHub Copilot), a partir das alterações de cada commit. 
- Enzo - "Houve commits que eu pedi à IA exemplos de mensagem de commit para o que eu havia feito e escolhia aquilo que parecia explicar melhor para quem ler o histórico de commits".
- **Conformidade**: Apesar das mensagens de commit serem geradas por IA, focamos manter a nossa essência do trabalho no conteúdo das alterações realizadas em cada commit, buscando seguir as regras sobre o uso de IA do CS50.

### Documentação

- **Revisões**: A IA foi utilizada para revisar o conteúdo do readme, identificando erros, partes faltando e dar sugestões de mudanças e ideias do que adicionar na documentação.
- **Textos provisórios**: Teve textos gerados por IA colados temporariamente para estruturar a documentação que já foram substituídos por conteúdo autoral.
- **Tradução**: A língua nativa dos desenvolvedores é o Português Brasileiro. Apesar de sabermos inglês, optamos por utilizar IA na tradução para o inglês da documentação e comentários, a fim de não cometer erros de tradução.
  - prompts usados :
    - Enzo - "Preciso traduzir os comentários e variáveis dos arquivos do backend. para inglês. mostre um plano de edição que garanta que tudo será traduzido corretamente, não cometa mudanças de significado por tradução errada." (claude plan mode)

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