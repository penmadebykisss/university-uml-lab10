"""JSON command input, interactive input, and a reproducible demonstration."""
import argparse, json, sys
from datetime import date
from pathlib import Path
from .domain import University, AdministrativeEmployee, ResearchAssociate, Lecturer

def execute(u, command):
    """All implemented user goals; no persistence or access-control claims."""
    d=dict(command); action=d.pop('action')
    if action=='employee':
        role=d.pop('role'); department_names=d.pop('institutes',[])
        if role=='administrative':employee=AdministrativeEmployee(**d)
        else:
            institutes=[]
            for faculty_name,institute_name in department_names:
                institutes.append(next(i for i in u.faculties[faculty_name].institutes if i.name==institute_name))
            kind={'research':ResearchAssociate,'lecturer':Lecturer}[role]
            employee=kind(institutes=institutes,**d)
        u.register_employee(employee)
        return 'Сотрудник зарегистрирован: '+employee.name
    if action=='faculty':
        faculty=u.create_faculty(**d);return 'Факультет создан: '+faculty.name
    if action=='institute':
        faculty=u.faculties[d.pop('faculty')];institute=faculty.add_institute(**d)
        return 'Кафедра создана: '+institute.name
    if action=='dean':u.set_dean(**d);return 'Декан назначен'
    if action=='project':
        d['starting_date']=date.fromisoformat(d['starting_date']);d['end_date']=date.fromisoformat(d['end_date'])
        project=u.create_project(**d);return 'Проект создан: '+project.name
    if action=='participation':
        participation=u.assign_project(**d)
        return f'Участие зарегистрировано: {participation.researcher.name}, {participation.hours:g} ч.'
    if action=='course':
        course=u.create_course(**d);return 'Курс создан: '+course.id
    if action=='teach':u.assign_course(**d);return 'Преподаватель назначен на курс'
    if action=='summary':return u.summary()
    raise ValueError('Неизвестная команда: '+action)

def run(scenario):
    u=University(scenario['university'])
    print('УНИВЕРСИТЕТСКАЯ ИНФОРМАЦИОННАЯ СИСТЕМА')
    for number,command in enumerate(scenario['commands'],1):
        print(f'[{number:02}] {execute(u,command)}')
    return u

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,help='JSON-файл сценария')
    p.add_argument('--demo',action='store_true',help='Пример из examples/demo.json')
    args=p.parse_args()
    try:
        if args.demo or args.input:
            path=args.input or Path(__file__).resolve().parents[1]/'examples/demo.json'
            run(json.loads(path.read_text(encoding='utf-8')))
        else:
            u=University(input('Название университета: ').strip())
            print('Команды вводятся по одной в JSON. Примеры: examples/demo.json. Выход: exit')
            while True:
                raw=input('Команда> ').strip()
                if raw=='exit':break
                try:print(execute(u,json.loads(raw)))
                except (ValueError,KeyError,TypeError,StopIteration) as error:print('Ошибка ввода:',error)
    except (ValueError,KeyError,TypeError,OSError,StopIteration) as error:
        print('Ошибка ввода:',error,file=sys.stderr);return 1
    return 0

if __name__=='__main__':raise SystemExit(main())
