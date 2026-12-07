"""Build the 2027 practice documents from retained school forms.

Run with the bundled document Python runtime. Only document.xml is changed in
the two school forms; the original templates and all other ZIP parts are kept.
"""
from copy import deepcopy
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse

from lxml import etree as E
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
STUDENT = 'Чжао Сунтао'
SUPERVISOR = 'Загорулько Юрий Алексеевич'
ROLE = 'к.т.н., доцент кафедры систем информатики НГУ, заведующий лабораторией искусственного интеллекта ИСИ СО РАН'
INSTITUTE = ('Федеральное государственное бюджетное учреждение науки Институт систем информатики '
             'им. А.П. Ершова Сибирского отделения Российской академии наук')
LAB = 'Лаборатория искусственного интеллекта'
ADDRESS = '630090, Российская Федерация, г. Новосибирск, проспект Академика Лаврентьева, 6'
THESIS = ('Разработка средств поддержки онтологически обогащённого поиска знаний '
          'для моделирования и восстановления NURBS-поверхностей')
TASK = ('Совершенствование и экспериментальная оценка онтологически обогащённого поиска '
        'в документации Open CASCADE для задач моделирования и восстановления NURBS-поверхностей')


def prop(parent, name, value=None):
    node = parent.find(qn('w:' + name))
    if node is None:
        node = E.SubElement(parent, qn('w:' + name))
    if value is not None:
        node.set(qn('w:val'), str(value))
    return node


def ppr(p):
    node = p.find(qn('w:pPr'))
    if node is None:
        node = E.Element(qn('w:pPr')); p.insert(0, node)
    return node


def rewrite(p, text, *, bold=None, size=None, regular=False):
    """Replace an editable slot using its own first run's formatting pattern."""
    seed = p.find('.//w:r', NS)
    rp = deepcopy(seed.find('w:rPr', NS)) if seed is not None and seed.find('w:rPr', NS) is not None else E.Element(qn('w:rPr'))
    if bold is not None:
        prop(rp, 'b', int(bold)); prop(rp, 'bCs', int(bold))
    if size is not None:
        prop(rp, 'sz', int(size * 2)); prop(rp, 'szCs', int(size * 2))
    if regular:
        prop(rp, 'i', 0); prop(rp, 'iCs', 0); prop(rp, 'color', '000000')
        prop(rp, 'u', 'none')
        prop(rp, 'vertAlign', 'baseline')
    for node in list(p):
        if node.tag != qn('w:pPr'):
            p.remove(node)
    r = E.SubElement(p, qn('w:r')); r.append(rp)
    for i, line in enumerate(text.split('\n')):
        if i: E.SubElement(r, qn('w:br'))
        t = E.SubElement(r, qn('w:t')); t.text = line
        t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    return p


def remove(p):
    p.getparent().remove(p)


def paragraph_after(anchor, pattern, text, *, bold=False):
    p = deepcopy(pattern)
    rewrite(p, text, bold=bold, size=12, regular=True)
    pr = ppr(p)
    for name in ['numPr', 'pageBreakBefore', 'keepNext', 'ind']:
        node = pr.find(qn('w:' + name))
        if node is not None: pr.remove(node)
    prop(pr, 'keepLines')
    spacing = prop(pr, 'spacing'); spacing.set(qn('w:after'), '100')
    anchor.addnext(p)
    return p


def write_package(source, target, xml):
    with ZipFile(source) as zin, ZipFile(target, 'w', ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            data = E.tostring(xml, encoding='UTF-8', xml_declaration=True, standalone=True) if info.filename == 'word/document.xml' else zin.read(info.filename)
            zout.writestr(info, data)


REQUIREMENTS = [
    'Цель — проверить, уменьшают ли ограничения по геометрическому объекту и операции ошибки терминологического и одношагового реляционного расширения запроса. Сравнение проводится с шестью реализованными режимами K, V, H, H+T, H+R, H+T+R; преимущество нового варианта заранее не предполагается.',
    'Углублённо изучить относящиеся к ВКР разделы OCCT 7.9.0: представление B-сплайновых поверхностей, аппроксимацию, pcurve и B-Rep, непрерывность, допуски и проверку корректности. Составить карту «объект — операция — термин — источник»; для разобранных API фиксировать смысл входов и результатов, условия применения и ограничения только по проверенному первоисточнику с версией и строками.',
    'Analysis Situs и статьи по геометрическим алгоритмам использовать при необходимости для чтения и объяснения конкретных пробелов. В основной эксперимент они автоматически не включаются. Добавление в индекс требует проверки права использования, локаторов и версии, нового снимка корпуса и одинакового корпуса для всех сравниваемых методов.',
    'Подготовить 10 новых разработочных и 30 новых английских тестовых вопросов. Разделить настройку и оценку; старые 30 тестовых вопросов использовать только для исторического сопоставления и регрессии. Зафиксировать вопросы до итоговой оценки, а правила и параметры — до запуска на тестовой выборке. Новые разметки хранить с их реальным происхождением в новом запуске; старые результаты не изменять.',
    'Разработать один вариант контекстного ограничения расширений и трассу решений. Сравнить его с исходными шестью режимами при одинаковых модели, корпусе, бюджете кандидатов и правилах прогрева. Рассчитать nDCG@10, MRR@10, Success@5, полноту внутри размеченного пула, парные разности и интервалы неопределённости; разобрать улучшения и ухудшения. Русские запросы рассматривать отдельно.',
    'Подготовить лёгкий локальный интерфейс с выдачей цитат, источников и путей расширения. Провести парный замер обычного поиска и прототипа с чередованием порядка способов, регистрацией успеха, времени и найденного доказательства. При единственном участнике представить результаты как авторскую апробацию. Вторую независимую проверку разметки привлекать при доступности эксперта; её отсутствие явно указать.',
    'Дополнить главы ВКР новыми методами, результатами и ограничениями. Планировать 15–20 часов работы в неделю; еженедельно сверять выполненные задачи с графиком. Сохранить локальное выполнение на CPU; разработка новой геометрической реконструкции, обучение моделей и полноценная платформа RAG в задание не входят.',
]

STAGES = [
    ('1.', 'Организационный этап', '20.01.27\n19–20 января',
     'Получить и согласовать задание; пройти предусмотренные инструктажи, ознакомиться с правилами организации. Оценить ресурсы и составить недельный план. УК-6.1.',
     'Индивидуальное задание; согласованный график; фактические записи об инструктажах.'),
    ('2.1.', 'OCCT, обзор и протокол', '31.01.27\n21–31 января',
     'Изучить пять тематических блоков OCCT, сопоставить термины и API с первоисточниками. Подготовить 10 новых разработочных и 30 тестовых вопросов, раздельный протокол настройки и оценки. УК-1.1, УК-1.2, УК-1.3; УК-6.1.',
     'Карта знаний OCCT, обзор, новые вопросы, протокол и план трудозатрат.'),
    ('2.2.', 'Контекстное расширение', '10.02.27\n1–10 февраля',
     'Реализовать один вариант ограничений по объекту и операции с объяснимой трассой. Проверить существенные сценарии и настроить только на разработочных данных. Вести недельный контроль работ. ОПК-1.3; УК-6.2.',
     'Код, конфигурация, тесты и протокол разработочных проверок.'),
    ('2.3.', 'Сравнительный эксперимент', '21.02.27\n11–21 февраля',
     'Заморозить новую версию. Выполнить сравнение семи вариантов, проверить релевантность, рассчитать метрики и парные различия, исследовать ошибки и ограничения. УК-1.2, УК-1.3; ОПК-1.3; УК-6.2.',
     'Снимок, ранжирования, оценки с происхождением, таблицы и разбор случаев.'),
    ('2.4.', 'Демонстрация и апробация', '27.02.27\n22–27 февраля',
     'Собрать локальный интерфейс на существующем поиске. Провести замер поиска доказательств по согласованному протоколу, фиксируя реальные попытки. Освоить необходимые средства и описать ограничения апробации. ОПК-1.3; УК-6.3.',
     'Демонстрация, журнал попыток, анализ успешности и времени.'),
    ('3.', 'Подготовка и защита материалов', '09.03.27\n28 февраля – 9 марта',
     'Обобщить результаты, дополнить ВКР, подготовить отчёт и презентацию, передать руководителю для отзыва. Материалы и репетиция готовы до 08.03; сдача и защита — 09.03 по порядку кафедры. УК-1.3; УК-6.2, УК-6.3.',
     'Отчёт, обновлённые главы ВКР, презентация; отзыв и защита по фактическому оформлению.'),
]
def task_form(source, target):
    with ZipFile(source) as z: xml = E.fromstring(z.read('word/document.xml'))
    ps = xml.xpath('//w:body/w:p', namespaces=NS)
    base = deepcopy(ps[31])
    rewrite(ps[8], 'Кафедра систем информатики')
    rewrite(ps[14], 'систем информатики', size=12)
    rewrite(ps[25], f'Обучающегося {STUDENT}, группа № 23216', bold=True)
    rewrite(ps[27], 'Тема задания: ' + TASK, bold=False)
    rewrite(ps[29], 'Место прохождения практики: ' + INSTITUTE + '.', bold=False)
    rewrite(ps[31], LAB + '. ' + ADDRESS + '.', bold=False)
    rewrite(ps[39], 'Руководитель ВКР: ' + SUPERVISOR + ', ' + ROLE + '.', bold=False)
    prop(ppr(ps[37]), 'pageBreakBefore')
    rewrite(ps[42], 'Виды работ и требования к их выполнению:', bold=True)
    anchor = ps[42]
    for text in REQUIREMENTS: anchor = paragraph_after(anchor, base, text)
    rewrite(ps[44], 'Виды отчётных материалов: письменный отчёт по установленной форме, электронная презентация, программный прототип, экспериментальные данные и обновлённые главы ВКР; отзыв руководителя оформляется по результатам практики.', bold=False)
    rewrite(ps[48], 'Совместный рабочий план-график', bold=True)
    prop(ppr(ps[48]), 'pageBreakBefore'); prop(ppr(ps[48]), 'keepNext')
    rewrite(ps[51], 'Задание утверждено на заседании кафедры систем информатики', bold=True)
    prop(ppr(ps[51]), 'pageBreakBefore')
    rewrite(ps[59], 'Руководитель ВКР: __________________  ' + SUPERVISOR, bold=True)
    rewrite(ps[60], '(подпись)    ' + ROLE, bold=False, size=10, regular=True)
    rewrite(ps[64], 'Задание принял(а) к исполнению: ________________  ' + STUDENT, bold=True)
    rewrite(ps[65], '(подпись обучающегося)', bold=False, size=9)
    for i in [23,26,28,30,40,43,46,47,49,50,52]: remove(ps[i])
    for i in [12,13,14,15,16,17,20,22,37,39,42,51,53,55,57,59,61,64,67,69,72]:
        prop(ppr(ps[i]), 'keepNext')
    for i in [17,57,59,61,64,72]:
        spacing = prop(ppr(ps[i]), 'spacing'); spacing.set(qn('w:before'),'300')
    for i in [57,58,59,60,61,62,64,65,67,68,69,70,72,73,74]: prop(ppr(ps[i]), 'keepLines')
    table = xml.xpath('//w:body/w:tbl', namespaces=NS)[0]
    rows = table.findall('w:tr', NS)
    prototype = deepcopy(rows[1])
    for row in rows[1:]: table.remove(row)
    header_pr = rows[0].find('w:trPr', NS)
    if header_pr is None: header_pr = E.SubElement(rows[0], qn('w:trPr'))
    prop(header_pr, 'tblHeader')
    for values in STAGES:
        row = deepcopy(prototype)
        rp = row.find('w:trPr', NS)
        if rp is None: rp=E.SubElement(row, qn('w:trPr'))
        prop(rp,'cantSplit')
        for cell,text in zip(row.findall('w:tc',NS),values):
            cps=cell.findall('w:p',NS); para=cps[0]
            for extra in cps[1:]: cell.remove(extra)
            rewrite(para,text,bold=False,size=9,regular=True)
            pr=ppr(para);prop(pr,'jc','left')
            spacing=prop(pr,'spacing');spacing.set(qn('w:line'),'240');spacing.set(qn('w:lineRule'),'auto')
        table.append(row)
    write_package(source,target,xml)


def application(source,target):
    with ZipFile(source) as z: xml=E.fromstring(z.read('word/document.xml'))
    ps=xml.xpath('//w:body/w:p',namespaces=NS)
    rewrite(ps[0],'Заведующему кафедрой систем информатики')
    rewrite(ps[3],'4 курса, группы № 23216')
    rewrite(ps[8],STUDENT)
    rewrite(ps[13],'Прошу направить меня на производственную практику (технологическую (проектно-технологическую) практику) в организацию* '+INSTITUTE+'.',bold=False)
    rewrite(ps[15],LAB+'.')
    rewrite(ps[17],ADDRESS+'.')
    rewrite(ps[19],'Сроки практики: с 19.01.2027 г. по 09.03.2027 г.')
    rewrite(ps[25],'Руководитель ВКР ___________  '+SUPERVISOR)
    rewrite(ps[26],'(подпись)    '+ROLE,size=10,regular=True)
    for i in [9,10,14,16,18,20]:remove(ps[i])
    for i in [22,24,25]:prop(ppr(ps[i]),'keepNext')
    for i in [22,25]:
        sp=prop(ppr(ps[i]),'spacing');sp.set(qn('w:before'),'300')
    for i in [13,15,17,19,22,23,25,26,28]:prop(ppr(ps[i]),'keepLines')
    write_package(source,target,xml)


def supervisor_note(target):
    d=Document();s=d.sections[0]
    s.page_width=Cm(21);s.page_height=Cm(29.7)
    s.top_margin=Cm(2);s.bottom_margin=Cm(2);s.left_margin=Cm(2.5);s.right_margin=Cm(2)
    for name in ['Normal','Title','Heading 1','Header']:
        st=d.styles[name];st.font.name='Times New Roman';st.font.size=Pt(12);st.font.color.rgb=RGBColor(0,0,0)
        rf=st.element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(rf.attrib):
            if 'theme' in a.lower():del rf.attrib[a]
        for a in ['ascii','hAnsi','eastAsia','cs']:rf.set(qn('w:'+a),'Times New Roman')
        for border in st.element.xpath('./w:pPr/w:pBdr'):border.getparent().remove(border)
        st.paragraph_format.line_spacing=1.1;st.paragraph_format.space_after=Pt(5)
    d.styles['Normal'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    d.styles['Title'].font.size=Pt(16);d.styles['Title'].font.bold=True
    d.styles['Title'].paragraph_format.alignment=WD_ALIGN_PARAGRAPH.CENTER
    d.styles['Heading 1'].font.bold=True;d.styles['Heading 1'].paragraph_format.keep_with_next=True
    d.styles['Heading 1'].paragraph_format.space_before=Pt(8)
    hp=s.header.paragraphs[0];hp.alignment=WD_ALIGN_PARAGRAPH.CENTER
    f=OxmlElement('w:fldSimple');f.set(qn('w:instr'),'PAGE');r=OxmlElement('w:r');t=OxmlElement('w:t');t.text='1';r.append(t);f.append(r);hp._p.append(f)
    d.core_properties.author=STUDENT;d.core_properties.title='Итоги первого этапа и предложение по практике 2027 года'
    def p(text):
        para=d.add_paragraph(text);para.paragraph_format.keep_together=True;return para
    def h(text):d.add_paragraph(text,'Heading 1')
    d.add_paragraph('ИТОГИ ЭТАПА И ПЛАН ПРАКТИКИ','Title')
    p('Чжао Сунтао, группа 23216. Для обсуждения с Юрием Алексеевичем Загорулько. Подготовлено 07.12.2026. Проект индивидуального задания на 19.01–09.03.2027.')
    h('Что подготовлено')
    p('Техническая часть первого этапа в основном завершена и подготовлена к докладу и защите. Работает локальный поиск по OCCT 7.9.0: 17 источников, 159 фрагментов, 34 понятия, 22 связи и шесть режимов поиска. На 30 английских вопросах сохранены ранжирования и 548 оценок релевантности. Пройдены 32 автоматических теста; пять файлов оценки воспроизводятся побайтово. Подготовлены этапный отчёт, презентация, демонстрация, технический комплект и черновики семи глав ВКР.')
    p('V получил nDCG@10 = 0,73874. Разность H+T+R относительно H составляет лишь +0,00018: четыре улучшения и четыре ухудшения. Общее преимущество комбинации не установлено. Обнаружена ошибка переноса слова tolerance из контекста аппроксимации в допуск ребра. Разметка выполнена с участием ИИ и подтверждена автором; второго независимого эксперта не было. Время работы человека пока не измерялось, официальная оценка и приёмка не зафиксированы.')
    h('Что предлагаю сделать в следующем периоде')
    p('Проверить, уменьшает ли учёт геометрического объекта и операции ошибки расширения. В январе — углублённо изучить тематические разделы OCCT и подготовить новые 10 разработочных и 30 тестовых вопросов. До 10.02 — реализовать один вариант ограничений; до 21.02 — провести сравнение с шестью исходными режимами. До 27.02 — подготовить лёгкую демонстрацию и провести реальный замер поиска доказательств. К 08.03 — обновить главы ВКР, отчёт и презентацию; 09.03 — сдача и защита по порядку кафедры. План рассчитан на 15–20 часов в неделю.')
    p('Основой остаётся OCCT. Analysis Situs и статьи по геометрическим алгоритмам предлагаю привлекать только при конкретной необходимости. Их включение в поисковый корпус потребует отдельной проверки источников и нового общего снимка. Старый эксперимент сохраняется; тестовые вопросы, уже использованные для анализа ошибок, не выдаются за новую независимую проверку.')
    h('Тема ВКР и вопросы для согласования')
    p('Предлагаю сохранить тему: «'+THESIS+'». Она соответствует исследованию поиска и допускает проверку как положительного, так и отрицательного результата. Практика конкретизирует её через совершенствование и экспериментальную оценку поиска.')
    p('Прошу согласовать содержание задания и график, прохождение практики в лаборатории искусственного интеллекта ИСИ СО РАН, а также определить руководителей практики от НГУ и принимающей организации. После согласования необходимо подписать задание и заявление; реквизиты назначения и инструктажей заполняются по фактическим документам. Возможность частичной независимой проверки разметки также предлагаю обсудить.')
    d.add_page_break()
    h('Текст сообщения для отправки руководителю')
    p('Тема: Итоги первого этапа ВКР и задание на практику 19.01–09.03.2027')
    p('Уважаемый Юрий Алексеевич!')
    p('Подготовил технические результаты первого этапа к докладу и защите: прототип с шестью режимами поиска по документации OCCT, воспроизводимый эксперимент на 30 английских вопросах, отчёт, демонстрацию и черновики глав ВКР. Корпус содержит 17 источников и 159 фрагментов. Проверки проходят, расчёт опубликованных показателей воспроизводится.')
    p('Общего преимущества терминологического и реляционного расширения пока не установлено: средняя разность nDCG@10 комбинации относительно гибридного поиска равна +0,00018. При этом анализ выявил конкретные ошибки выбора предметного смысла, например смешение допуска аппроксимации с допуском ребра.')
    p('На практику с 19 января по 9 марта 2027 года предлагаю углубить изучение OCCT, добавить ограничения расширения по объекту и операции и проверить их на новой выборке. Затем планирую сделать лёгкую демонстрацию, измерить время поиска доказательств и дополнить ВКР. Analysis Situs и геометрические статьи рассматриваю как дополнительные материалы при необходимости. Материалы планирую подготовить до 8 марта.')
    p('Прилагаю проект индивидуального задания и заявление на практику в лаборатории искусственного интеллекта ИСИ СО РАН. Предлагаю сохранить нынешнюю тему ВКР. Прошу посмотреть задачи и сроки, подтвердить место практики и уточнить, кто должен быть указан руководителями практики от НГУ и организации. Если план подходит, прошу согласовать документы для подписания. Буду благодарен за замечания и возможность кратко показать результаты.')
    p('С уважением,\nЧжао Сунтао\nГруппа 23216').alignment=WD_ALIGN_PARAGRAPH.LEFT
    d.save(target)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir',type=Path,default=ROOT/'reports/practice_2027')
    args=parser.parse_args();out=args.output_dir.resolve();out.mkdir(parents=True,exist_ok=True)
    templates=ROOT/'实习模板'
    task_form(next(templates.glob('Прил 1_*.docx')),out/'Индивидуальное_задание_Чжао.docx')
    application(next(templates.glob('Прил 4_*.docx')),out/'Заявление_на_практику_Чжао.docx')
    supervisor_note(out/'Сообщение_руководителю_Чжао.docx')
    for f in out.glob('*.docx'):print(f)


if __name__=='__main__':main()
