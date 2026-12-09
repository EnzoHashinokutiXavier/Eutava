from dataclasses import dataclass, field
from datetime import date, timedelta
import calendar

@dataclass
class Course:
    name: str
    max_abs: int
    default_present: bool
    start_date: date
    end_date: date
    schedule: dict = field(default_factory=dict)
    attendances: dict = field(default_factory=dict)
    holidays: list = field(default_factory=list)
    # uso de ia : foi recomendado usar default_factory para criar dicionarios e listas vazias em cada instância da classe para não compartilharem o mesmo dicionário

# retorna a descrição do feriado se o dia for feriado, ou None se não for
def holiday_desc(course, day):
    for inicio, fim, desc in course.holidays: # cada feriado é uma tupla (inicio, fim, desc)
        if inicio <= day <= fim:
            return desc
    return None

# retorna informações sobre o dia: se é aula, feriado, futuro, passado
def day_info(course, day, today):
    # se o dia está fora do período da matéria, retorna "out"
    if (day < course.start_date or day > course.end_date):
        return {"type": "out"}

    # se o dia é feriado, retorna "holiday" com a descrição do feriado
    schedules_day = course.schedule.get(day.weekday(), 0)
    attendances_day = course.attendances.get(day)
    holiday_description = holiday_desc(course, day)

    if (holiday_description):
        return {"type": "holiday", "desc": holiday_description, "schedules": 0, "absences": 0}

    if not schedules_day and not attendances_day:
        return {"type": "none"}

    # se o dia tem registro de presença/ausência, retorna o tipo de dia com base nos registros
    if (attendances_day):
        classes, absences = attendances_day
        if (classes == 0):
            return {"type": "noclass", "schedules": 0, "absences": 0}

        if (absences == 0):
            t = "present"
        elif (absences >= classes):
            t = "missed"
        else:
            t = "partial"
        return {"type": t, "schedules": classes, "absences": absences}

    # se o dia não tem registro, mas é um dia de aula, retorna pending se for hoje, future se for depois de hoje, e present ou missed se for antes de hoje dependendo do default_present da matéria
    if day > today:
        return {"type": "future", "schedules": schedules_day, "absences": 0}
    
    if day == today:
        return {"type": "pending", "schedules": schedules_day, "absences": 0}

    if (course.default_present):
        return {"type": "present", "schedules": schedules_day, "absences": 0, "auto": True}
    
    return {"type": "missed", "schedules": schedules_day, "absences": schedules_day, "auto": True}

# retorna estatísticas da matéria: quantas faltas foram usadas, qual o limite de faltas, e se está em risco, aviso ou seguro
def course_stats(course, today, warn_at):
    used = 0
    day = course.start_date # day recebe o primeiro dia da matéria

    # percorre todos os dias da matéria e conta quantas faltas foram usadas, ignorando feriados e dias sem aula
    while day <= course.end_date:
        info = day_info(course, day, today)
        if info["type"] in ["present", "partial", "missed"]:
            used += info["absences"]
        day += timedelta(days=1)
    
    if used >= course.max_abs:
        return {"used": used, "max": course.max_abs, "status": "risk"}
    elif used / course.max_abs * 100 >= warn_at:
        return {"used": used, "max": course.max_abs, "status": "warn"}
    else:
        return {"used": used, "max": course.max_abs, "status": "safe"}


# dias de aula da matéria que caem em feriado (aulas canceladas)
# retorna uma lista de {"day", "desc", "classes"} em ordem de data
def holiday_classes(course):
    result = []
    day = course.start_date

    while day <= course.end_date:
        classes = course.schedule.get(day.weekday(), 0)
        if classes:
            desc = holiday_desc(course, day)
            if desc:
                result.append({"day": day, "desc": desc, "classes": classes})
        day += timedelta(days=1)

    return result

# transforma o texto que vem da URL ex: (?m=2026-09) em ano e mês: (2026, 9)
# se o texto vier vazio ou errado, usa o mês de hoje
def parse_month(value, today):

    # se não veio nada na URL (?m= não existe), usa o mês de hoje
    if not value:
        return today.year, today.month

    try:
        # separa o texto pelo "-"  ex: ["2026", "09"]
        partes = value.split("-")

        # converte cada parte pra número  ex: "2026" vira 2026, "09" vira 9
        year = int(partes[0])
        month = int(partes[1])

        # cria uma data pra testar se ano e mês são válidos
        # se falhar dá ValueError 
        date(year, month, 1)
        # uso de ia : recomendação de criar uma data para validação 

        # anos muito distantes quebraram o calendário em testes
        if year < 1900 or year > 2100:
            return today.year, today.month

        return year, month

    # ValueError: texto que não é número ou mês inválido 
    # IndexError: texto sem "-" 
    except (ValueError, IndexError):
        return today.year, today.month

# inverso de parse_month ex:(2026, 9) vira "2026-09"
# usado pra montar os links ?m= das setas
def format_month(year, month):

    # :02d completa com 0 na frente de numero de um digito
    return f"{year}-{month:02d}"
    
# delta anda um mês pra trás ou pra frente (-1 ou + 1)
# para usar nas setas ‹ › do calendário
def shift_month(year, month, delta):

    # soma o delta ao mês 
    month = month + delta

    # se passou de dezembro, vira janeiro do ano seguinte
    if month == 13:
        month = 1
        year = year + 1

    # se ficou antes de janeiro, vira dezembro do ano anterior
    elif month == 0:
        month = 12
        year = year - 1

    return year, month

# monta o calendário de um mês, pronto pro template só desenhar
# retorna uma lista de semanas, e cada semana é uma lista de 7 dias
def month_grid(course, year, month, today):

    # firstweekday -> 0 = segunda 6 = domingo
    cal = calendar.Calendar(firstweekday=6)

    # monthdatescalendar devolve as semanas do mês, cada uma com 7 dias
    # ele inclui dias do mês anterior ou seguinte pra completar a primeira e a última semana
    semanas_do_mes = cal.monthdatescalendar(year, month)

    weeks = []  # lista de semanas

    # para cada semana
    for semana in semanas_do_mes:
        # dias da semana
        days = []  
        # para cada dia da semana
        for day in semana:
            # day_info diz o tipo do dia: present, missed, future, holiday
            info = day_info(course, day, today)

            # True se o dia é do mês que está sendo mostrado, False se é um dia "emprestado" do mês anterior ou seguinte
            in_month = (day.month == month)

            # o dia só pode ser clicado se for do mês mostrado e for um dia com aula ou registro (passado, hoje ou futuro)
            # future é clicável pra poder marcar "No class" antes do dia
            # out fica de fora por não estar no período da matéria, none por ser dia sem aula e holiday por ser feriado
            clickable = in_month and info["type"] in ["present", "missed", "partial", "noclass", "pending", "future"]

            # junta informações do dia num dicionário pro template usar
            days.append({
                "date": day,
                "in_month": in_month,
                "info": info,
                "clickable": clickable,
            })
        weeks.append(days) # junta dias 
    return weeks # retorna lista de semanas