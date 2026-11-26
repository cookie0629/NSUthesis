import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const runtime = process.env.VK_STAGE_ARTIFACT_TOOL;
if (!runtime) throw new Error('Set VK_STAGE_ARTIFACT_TOOL to the bundled artifact_tool.mjs');
const { Presentation, PresentationFile } = await import(pathToFileURL(runtime).href);
const output = process.argv[2];
if (!output) throw new Error('Supply a new PPTX path');
const relativeRun = 'experiments/runs/formal_20261030T100656Z_b37dc5fd';
const metrics = JSON.parse(await fs.readFile(path.join(root, relativeRun, 'scoring/metrics.json'), 'utf8'));
const deck = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const color = { ink: '#132944', teal: '#08646A', dim: '#425671', paper: '#F7FAFB', pale: '#EAF4F4' };
const format = (value, digits = 5) => value.toFixed(digits).replace('.', ',');

function text(slide, value, left, top, width, height, options = {}) {
  const shape = slide.shapes.add({ name: options.name ?? value.slice(0, 32), geometry: 'textbox',
    position: { left, top, width, height }, fill: 'none', line: { fill: 'none', width: 0 } });
  shape.text = value;
  shape.text.style = { typeface: 'Arial', fontSize: options.size ?? '23pt', bold: options.bold ?? false,
    color: options.color ?? color.ink, alignment: options.alignment ?? 'left', verticalAlignment: 'middle',
    insets: { left: 0, right: 0, top: 0, bottom: 0 } };
  return shape;
}

function page(number, title, notes) {
  const slide = deck.slides.add();
  slide.background.fill = color.paper;
  text(slide, title, 80, 63, 1120, 108, { size: '36pt', bold: true });
  text(slide, `${number} / 8`, 1100, 662, 100, 29, { size: '13pt', color: color.dim, alignment: 'right' });
  slide.speakerNotes.text = notes;
  return slide;
}

function entries(slide, items, firstTop = 198) {
  items.forEach(([label, body], index) => {
    const top = firstTop + index * 137;
    text(slide, label, 80, top, 290, 69, { size: '23pt', bold: true, color: color.teal });
    text(slide, body, 390, top - 5, 805, 100);
  });
}

let slide = deck.slides.add();
slide.background.fill = '#122943';
text(slide, 'НГУ  ·  Факультет информационных технологий', 80, 62, 1120, 43,
  { size: '19pt', color: '#BFE8E6' });
text(slide, 'Поиск знаний для моделирования\nи восстановления NURBS-поверхностей', 80, 168, 1120, 230,
  { size: '41pt', bold: true, color: '#FFFFFF' });
text(slide, 'Результаты этапа ВКР  ·  24 ноября 2026 г.', 80, 438, 1120, 46,
  { size: '22pt', color: '#BFE8E6' });
text(slide, 'Чжао Сунтао, группа 23216\nРуководитель  Юрий Алексеевич Загорулько', 80, 535, 1120, 92,
  { size: '21pt', color: '#FFFFFF' });
slide.speakerNotes.text = 'Тема ВКР: «Разработка средств поддержки онтологически обогащённого поиска знаний для моделирования и восстановления NURBS-поверхностей». Представлены измерения этапа. Полный текст: reports/stages/stage_report_ru.md.';

slide = page(2, 'Корпус и шесть режимов поиска',
  'OCCT 7.9.0, коммит 858dd02fed80c8ca68cf1d70a6e03ecf97f849ca. Источники методов: Robertson и Zaragoza, DOI 10.1561/1500000019; Wang и др., arXiv:2402.05672; Cormack и др., DOI 10.1145/1571941.1572114.');
entries(slide, [['Корпус и онтология', '17 файлов OCCT 7.9.0 и 159 фрагментов. В онтологии 34 понятия и 22 связи с цитатами.'],
  ['Базовые режимы', 'K по BM25, V по векторам E5 и H со слиянием рангов RRF.'],
  ['Обогащение', 'H+T добавляет термины, H+R возвращает фрагменты по одному отношению. H+T+R совмещает оба механизма.']]);

slide = page(3, 'Английский эксперимент',
  `Ранжирования, пул и оценки: ${relativeRun}. 24 ноября автор подтвердил проверку комплекта с помощью ИИ. Происхождение каждой оценки сохранено. Методика и ограничения: thesis/chapters/05_experiment_ru.md.`);
entries(slide, [['30 вопросов', 'Пять категорий. Для каждого вопроса шесть выдач по десять фрагментов.'],
  ['548 оценок', 'Автор подтвердил проверку комплекта с ИИ. Сохранены 94 исходные оценки автора с проверкой Codex и 454 дополнения Codex.'],
  ['Контроль', 'Все вопросы включены в расчёт. Второй независимый эксперт не участвовал.']]);

slide = page(4, 'Качество и задержка поиска',
  `Числа из ${relativeRun}/scoring/metrics.json. nDCG учитывает уровни 0–2. В MRR и Success прямое доказательство соответствует уровню 2. Пуловая Recall использует уровни 1 и 2. Задержка — медиана по тридцати сохранённым медианам после прогрева.`);
const headers = ['Метод', 'nDCG@10', 'MRR@10', 'Success@5', 'Recall@10 в пуле', 'Медиана, мс'];
const values = [headers, ...Object.entries(metrics.macro).map(([method, row]) => [method,
  format(row.ndcg_at_10), format(row.mrr_at_10), format(row.success_at_5), format(row.pool_recall_at_10),
  format(1000 * row.search_seconds_median, 2)])];
const table = slide.tables.add({ rows: values.length, columns: headers.length, left: 80, top: 181,
  width: 1120, height: 365, columnWidths: [139, 169, 160, 175, 249, 228], values });
table.borders.assign({ style: 'solid', fill: '#CBD8E2', width: 1 });
for (let row = 0; row < values.length; row += 1) {
  table.rows[row].height = 52;
  const range = table.cells.block({ row, column: 0, rowCount: 1, columnCount: headers.length });
  range.fill = row === 0 ? color.pale : '#FFFFFF';
  range.textStyle.color = color.ink;
  range.textStyle.fontSize = 23;
  range.textStyle.bold = row === 0 || values[row][0] === 'V';
  for (let col = 0; col < headers.length; col += 1) {
    table.getCell(row, col).text.style = { typeface: 'Arial', fontSize: '17pt',
      bold: row === 0 || values[row][0] === 'V', color: color.ink };
  }
}
text(slide, 'V лидирует по nDCG@10. У H+T максимальная полнота в оценённом пуле.', 80, 567, 1120, 62,
  { size: '21pt', color: color.teal });

slide = page(5, 'Совмещение терминов и отношений',
  `Основное сравнение H+T+R с H. ${relativeRun}/scoring/metrics.json, paired_ndcg_summary. 4 улучшения, 4 ухудшения и 22 совпадения. Медианы задержки 92,30 и 45,80 мс.`);
const paired = metrics.paired_ndcg_summary;
text(slide, `+${format(paired.mean_difference)}`, 80, 179, 550, 146, { size: '68pt', bold: true, color: color.teal });
text(slide, 'Средняя разность nDCG@10\nмежду H+T+R и H', 85, 330, 550, 100, { size: '25pt' });
text(slide, `${paired.improved} вопроса улучшились\n${paired.declined} ухудшились\n${paired.tied} совпали`, 675, 203, 490, 219,
  { size: '29pt', bold: true });
text(slide, 'Медиана задержки выросла с 45,80 до 92,30 мс.', 85, 498, 1110, 70, { size: '25pt' });

slide = page(6, 'Когда расширение меняет выдачу',
  'Случаи test_en_012, test_en_004 и test_en_001. Источники OCCT 7.9.0: https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRep/BRep_Tool.hxx#L119-L125; https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/GeomConvert/GeomConvert_ApproxSurface.hxx#L27-L29.');
entries(slide, [['+0,26851', 'CurveOnSurface. Связь rel_018 подняла прямое доказательство о параметрической кривой с места 2 на место 1.'],
  ['−0,22629', 'Tolerance при аппроксимации. Связь rel_005 подняла описание допуска ребра, относящееся к другой операции.'],
  ['0,00000', 'Restriction. В обоих списках первой осталась цитата об адаптации грани и её диапазоне U/V.']]);

slide = page(7, 'Ссылка на доказательство в живом поиске',
  'Демонстрация: reports/demos/live_demo_guide_ru.md. Исходник https://github.com/Open-Cascade-SAS/OCCT/blob/858dd02fed80c8ca68cf1d70a6e03ecf97f849ca/src/BRepCheck/BRepCheck_Analyzer.hxx#L138-L146.');
text(slide, 'SameParameter edge tolerance validity', 80, 192, 1120, 68,
  { size: '28pt', bold: true, color: color.teal });
text(slide, 'H+T+R → BRepCheck_Analyzer.hxx, строки 138–146', 80, 294, 1120, 73, { size: '26pt' });
text(slide, 'rel_003 связывает SameParameter с проверкой корректности формы. Откройте locator и сверьте условия в комментарии.',
  80, 398, 1100, 140, { size: '24pt' });

slide = page(8, 'Границы результата',
  'Русская серия: reports/stages/translation_exploration_ru.md. Первые ID совпали в 2/10 и 5/10 пар, покрытие 56/100 и 63/100. Технический протокол: reports/stages/technical_acceptance_ru.md.');
entries(slide, [['Качество', 'У сочетания T и R на 30 вопросах почти нулевая средняя разность nDCG@10 относительно H.'],
  ['Русский запрос', 'Первый фрагмент совпал с английской выдачей в 2 из 10 пар напрямую и в 5 из 10 после перевода. Покрытие метками неполное.'],
  ['Практическая проверка', 'Для переноса результата нужны дополнительные задания и независимая оценка. Время работы пользователя предстоит измерить.']]);

const renderDir = process.argv[3];
if (renderDir) {
  await fs.mkdir(renderDir, { recursive: true });
  for (const [index, item] of deck.slides.items.entries()) {
    const png = await deck.export({ slide: item, format: 'png', scale: 1 });
    await fs.writeFile(path.join(renderDir, `slide-${index + 1}.png`), new Uint8Array(await png.arrayBuffer()));
  }
}
const pptx = await PresentationFile.exportPptx(deck);
await pptx.save(output);
