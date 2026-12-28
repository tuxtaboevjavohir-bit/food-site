// Разделы «Склад», «Ингредиенты», «Техкарты». Общие помощники ($, t, esc, bApi, fmt, sendWA…) — в index.html
Object.assign(I18N.ru, {
  tab_cards: "Техкарты", tab_ingr: "Ингредиенты",
  s_all: "Все точки", s_place: "Место", s_use: "расход по продажам за", s_loaded: "продажи загружены", s_refresh: "Обновить данные", s_loading: "Загружаю…",
  s_7: "7 дней", s_30: "30 дней", s_month: "Этот месяц", s_dates: "Даты", s_show: "Показать", s_hist: "История движений", s_ctl: "Контроль", s_prod: "Цех", s_buy: "Закупить и довезти", s_excel: "Загрузить из Excel",
  s_byp: "Остатки по точкам", s_byp_h: "Нажмите на точку, чтобы открыть подробный склад и внести движения", s_ing: "Ингредиент", s_usedall: "Расход за период, всего",
  s_nocard: "Продано без техкарты: {n}", s_nocard_h: "По этим блюдам склад не списывается. Заполните техкарты, и расход посчитается сам.", s_dish: "Блюдо", s_sold: "Продано", s_rev: "Выручка", s_fill: "Заполнить техкарту",
  s_receipt: "Приход от поставщика", s_transfer: "Отгрузка на точку", s_get: "Получить со склада", s_writeoff: "Списание", s_count: "Инвентаризация",
  s_att: "Требуют внимания: {n}", s_att0: "Минусов и низких остатков нет.", s_att_h: "«Минус» значит, что по продажам ушло больше, чем было: не внесён приход, неверная техкарта или недостача.",
  s_empty: "Без остатков: {n}", s_empty_h: "По ним ещё не было прихода или инвентаризации в этом месте. Проведите инвентаризацию, с неё начнётся учёт.", s_empty0: "Учёт ведётся по всем ингредиентам.",
  s_left: "Остатки", s_left_h: "Остаток = последняя инвентаризация + приход − списание − расход по продажам после неё", s_qty: "Остаток", s_status: "Статус", s_days: "Хватит на", s_used: "Расход за период", s_last: "Инвентаризация",
  s_in: "Приход после", s_out: "Списано после", s_sale: "Продано после", s_ok: "в норме", s_minus: "минус", s_low: "мало", s_none: "нет данных", s_d: "дн", s_since: "нет (учёт с {d})",
  s_back: "← К складу", s_when: "Дата", s_note: "Комментарий", s_note_ph: "кто привёз, номер накладной", s_to: "Куда", s_price: "цена", s_many: "сколько", s_onwh: "на складе", s_calc: "по расчёту",
  s_receipt_h: "Впишите, что пришло. Пустые строки не сохраняются. Цена за кг, литр или штуку, если нужна себестоимость.", s_writeoff_h: "Испортилось, брак, питание сотрудников. Пустые строки не сохраняются.",
  s_count_h: "Впишите, сколько есть на самом деле сейчас. Нет продукта: впишите 0. Пустые строки не меняются.", s_transfer_h: "Товар уходит со склада и приходит на точку одной операцией.",
  s_over: "Отгрузить можно и больше, чем числится на складе: тогда остаток уйдёт в минус.", s_go_receipt: "Записать приход", s_go_writeoff: "Списать", s_go_count: "Сохранить инвентаризацию", s_go_transfer: "Отгрузить", s_done: "Сохранено: {n}",
  s_leave: "Введённые числа не сохранены. Уйти без сохранения?",
  h_at: "Когда", h_kind: "Тип", h_qty: "Количество", h_calc: "По расчёту", h_diff: "Расхождение", h_del: "удалить", h_del_q: "Удалить движение? Остаток пересчитается.", h_none: "За этот период движений нет.", h_more: "Показаны последние 1500 строк. Выберите период короче.", h_lock: "из накладной",
  h_in: "Приход", h_ship_out: "Отгрузка на точку", h_ship_in: "Поступление", h_writeoff: "Списание", h_count: "Инвентаризация", h_import: "Загрузка из файла", h_prod_in: "Сделано в цехе", h_prod_out: "Ушло в цех", h_tot: "на {p}", h_from: "со склада",
  b_h: "Закупить на склад", b_h2: "«По норме»: сколько не хватает до нормы склада. «По продажам»: сколько ушло вчера на всех точках.", b_c: "Довезти: {p}", b_c2: "Сколько не хватает до нормы точки.", b_no: "Всё в норме, ничего не нужно.", b_wa: "Отправить в WhatsApp", b_nosup: "Без поставщика", b_only: "В список попадают ингредиенты с отметкой «В WhatsApp: да».", b_left: "есть",
  i_sub: "Общий справочник для всех точек: из них собираются техкарты и ведётся склад.", i_sup: "Поставщики", i_add: "Добавить ингредиент", i_name: "Название", i_name_ph: "например, Курица филе", i_unit: "Измеряется", i_min: "Минимальный остаток", i_minall: "Минимальный остаток (сразу всем точкам)", i_supp: "Поставщик", i_nosup: "— не выбран —", i_addb: "Добавить",
  i_g: "вес (кг, г)", i_ml: "объём (л, мл)", i_pcs: "штуки", i_hint: "Минимальный остаток и норма задаются отдельно для склада и каждой точки: выберите место над таблицей. Ниже минимума склад показывает «мало». Норма склада: сколько закупать у поставщика. Норма точки: сколько должно лежать на точке. Готовый список смотрите в «Склад → Закупить и довезти».",
  i_ref: "Справочник: {n}", i_refh: "Минимум, норма и стартовый остаток — для места «{p}». Стартовый остаток при сохранении записывается как инвентаризация.", i_all: "заполнить остатки все сразу", i_clear: "Очистить остаток", i_clear_q: "Обнулить все остатки в месте «{p}»? Запишется инвентаризация с нулями, её можно удалить в истории движений.",
  i_norm: "Норма", i_buy: "Закуп", i_bn: "по норме склада", i_bs: "по продажам", i_wa: "В WhatsApp", i_yes: "да", i_no: "нет", i_start: "Стартовый остаток", i_now: "сейчас по расчёту", i_never: "остаток ещё не вводился", i_cards: "В техкартах", i_del: "убрать", i_del_q: "Убрать «{n}» из справочника?", i_save: "Сохранить всё", i_saveh: "Сохраняются только изменённые строки. Минимум, норма и стартовый остаток — для «{p}».", i_nochg: "Нет изменений", i_chg: "Изменено строк: {n}", i_find: "Найти ингредиент", i_pack: "в упаковке",
  c_sub: "Состав блюд: сколько каждого ингредиента уходит на одну порцию. Одна техкарта действует на всех точках.", c_names: "Названия блюд", c_filled: "Заполнено техкарт", c_of: "{a} из {b}", c_cov: "Покрывают продаж за 30 дней", c_covh: "по количеству проданных порций", c_no: "Без техкарты, но продаются", c_noh: "начните с них, они сверху списка", c_find: "Найти блюдо", c_all: "Все", c_without: "Без техкарты", c_with: "Заполненные",
  c_cat: "Категория", c_pts: "Точки", c_30: "Продано за 30 дней", c_card: "Техкарта", c_ingr: "{n} ингр.", c_none: "нет", c_edit: "Изменить", c_fillb: "Заполнить", c_nothing: "Ничего не найдено.", c_nopal: "Касса Paloma не подключена: видны только блюда с техкартами.",
  c_norm: "Норма на одну порцию. При каждой продаже эти количества списываются с точки.", c_back: "← Все техкарты", c_comp: "Состав на 1 порцию", c_save: "Сохранить техкарту", c_more: "Больше строк", c_hint: "Чтобы убрать ингредиент, выберите «—». Если очистить все строки, техкарта удалится.", c_now: "Сейчас в техкарте", c_nowno: "Техкарты пока нет.", c_ch: "изменено", c_menu: "В меню точек", c_menuno: "В меню касс этого блюда нет.", c_delq: "Все строки пустые. Удалить техкарту?", c_saved: "Техкарта сохранена",
  n_sub: "На кассах одно блюдо записано по-разному. Склейте названия, и техкарта с продажами станут общими.", n_h: "Склеить вручную", n_a: "Первое", n_b: "Второе", n_m: "Основное название", n_go: "Склеить", n_sim: "Похожие названия", n_simno: "Похожих названий не нашлось.", n_done: "Уже склеено", n_var: "Варианты", n_un: "отделить", n_unq: "Отделить «{n}»? Блюдо снова станет отдельным.", n_none: "Пока ничего не склеено.", n_ok: "Склеено",
  w_h: "Написать складу", w_sub: "Напишите или вставьте сообщение как есть, можно с фото накладной. Сайт сам запишет на нужную точку.", w_ph: "28а остаток: курица 5 кг, лаваш 40\nна 13 отправил крылья 20 кг\nпришло на 28а: кола литр 20", w_photo: "📷 Фото", w_go: "Записать", w_wait: "Читаю…", w_log: "Последние сообщения", w_undo: "отменить", w_undoq: "Отменить эту запись?", w_undone: "отменено", w_none: "Пока сообщений нет.", w_files: "Фото: {n}",
  w_q1: "Что везти", w_q4: "Остатки", w_q2: "Сводка", w_q3: "Недостача", w_auto: "Писать в группу самому", w_rem: "Напоминание об остатках", w_sum: "Утренняя сводка", w_wk: "По понедельникам вместе со сводкой приходит недостача за неделю.",
  w_link: "последняя связь", w_grp: "Группа WhatsApp", w_grp_on: "Подключена. Сайт читает сообщения и отвечает прямо в группе.", w_grp_off: "Создайте группу, добавьте в неё номер, подключённый к Green API, и выберите её здесь.", w_grp_key: "Сначала впишите ключи Green API в Render: GREEN_API_ID и GREEN_API_TOKEN.", w_pick: "Выбрать группу", w_grp_un: "Отключить", w_grp_id: "или впишите id: 120363…@g.us", w_save: "Подключить",
  o_sub: "Каждому поставщику в его WhatsApp-группу раз в день уходит список закупа: чего не хватает до нормы склада.", o_auto: "Автоотправка", o_on: "включена", o_off: "выключена", o_ton: "Включить", o_toff: "Выключить",
  o_onq: "Включить автоотправку? Сначала выключите её на втором сайте (foodhousekz), иначе поставщики получат заказ дважды. Первые заказы уйдут в назначенное время, если оно сегодня ещё не прошло.",
  o_onh: "Заказы уходят сами в указанное время.", o_offh: "Сейчас заказы сами не уходят. Включайте только после того, как выключите отправку на втором сайте, иначе поставщики получат заказ дважды.",
  o_nokey: "WhatsApp ещё не подключён. Впишите ключи Green API в Render: Environment → GREEN_API_ID и GREEN_API_TOKEN. Без них список можно скопировать или отправить самому.",
  o_add: "Добавить поставщика", o_chat: "WhatsApp-группа (id чата)", o_time: "Время", o_items: "Ингредиентов", o_save: "Сохранить", o_del: "удалить", o_delq: "Удалить поставщика «{n}»?", o_last: "отправлено", o_list: "Заказ на сегодня", o_listh: "Так он уйдёт в группу поставщика.", o_send: "Отправить в группу", o_sendq: "Отправить заказ в группу «{n}» сейчас?", o_again: "Сегодня заказ «{n}» уже отмечен как отправленный. Отправить ещё раз?", o_copy: "Скопировать", o_copied: "Скопировано", o_empty: "Всё в норме, заказывать нечего.", o_rest: "Без поставщика", o_resth: "Выберите поставщика в «Ингредиентах», и эти позиции попадут в его заказ.", o_sent: "Отправлено",
  s_silent: "Касса не ответила ({p}): сегодняшние продажи там пока не вычтены.", s_err: "Касса ответила с ошибкой, продажи могут быть неполными: ",
});
Object.assign(I18N.kk, {
  tab_cards: "Техкарталар", tab_ingr: "Ингредиенттер",
  s_all: "Барлық нүктелер", s_place: "Орын", s_use: "сатылым бойынша шығын:", s_loaded: "сатылым жүктелді", s_refresh: "Деректерді жаңарту", s_loading: "Жүктелуде…",
  s_7: "7 күн", s_30: "30 күн", s_month: "Осы ай", s_dates: "Күндер", s_show: "Көрсету", s_hist: "Қозғалыс тарихы", s_ctl: "Бақылау", s_prod: "Цех", s_buy: "Сатып алу және жеткізу", s_excel: "Excel-ден жүктеу",
  s_byp: "Нүктелер бойынша қалдық", s_byp_h: "Толық қойманы ашу және қозғалыс енгізу үшін нүктені басыңыз", s_ing: "Ингредиент", s_usedall: "Кезең шығыны, барлығы",
  s_nocard: "Техкартасыз сатылды: {n}", s_nocard_h: "Бұл тағамдар қоймадан шегерілмейді. Техкартасын толтырыңыз, шығын өзі есептеледі.", s_dish: "Тағам", s_sold: "Сатылды", s_rev: "Түсім", s_fill: "Техкарта толтыру",
  s_receipt: "Жеткізушіден кіріс", s_transfer: "Нүктеге жөнелту", s_get: "Қоймадан алу", s_writeoff: "Есептен шығару", s_count: "Түгендеу",
  s_att: "Назар аударыңыз: {n}", s_att0: "Минус пен аз қалдық жоқ.", s_att_h: "«Минус» — сатылым бойынша бар мөлшерден көп кеткен: кіріс енгізілмеген, техкарта қате немесе кем шыққан.",
  s_empty: "Қалдығы жоқ: {n}", s_empty_h: "Бұл орында олар бойынша кіріс не түгендеу болған жоқ. Түгендеу жасаңыз, есеп содан басталады.", s_empty0: "Барлық ингредиент бойынша есеп жүріп тұр.",
  s_left: "Қалдықтар", s_left_h: "Қалдық = соңғы түгендеу + кіріс − есептен шығару − содан кейінгі сатылым шығыны", s_qty: "Қалдық", s_status: "Күйі", s_days: "Жетеді", s_used: "Кезең шығыны", s_last: "Түгендеу",
  s_in: "Кейінгі кіріс", s_out: "Кейінгі шығару", s_sale: "Кейінгі сатылым", s_ok: "қалыпты", s_minus: "минус", s_low: "аз", s_none: "дерек жоқ", s_d: "күн", s_since: "жоқ (есеп {d} бастап)",
  s_back: "← Қоймаға", s_when: "Күні", s_note: "Түсініктеме", s_note_ph: "кім әкелді, жүкқұжат нөмірі", s_to: "Қайда", s_price: "бағасы", s_many: "қанша", s_onwh: "қоймада", s_calc: "есеп бойынша",
  s_receipt_h: "Не келгенін жазыңыз. Бос жолдар сақталмайды. Өзіндік құн керек болса, кг, литр не дана бағасын жазыңыз.", s_writeoff_h: "Бұзылған, ақау, қызметкерлер тамағы. Бос жолдар сақталмайды.",
  s_count_h: "Қазір шын мәнінде қанша бар екенін жазыңыз. Өнім жоқ болса, 0 жазыңыз. Бос жолдар өзгермейді.", s_transfer_h: "Тауар қоймадан кетіп, нүктеге бір операциямен келеді.",
  s_over: "Қоймада көрсетілгеннен көп жөнелтуге болады: онда қалдық минусқа кетеді.", s_go_receipt: "Кірісті жазу", s_go_writeoff: "Есептен шығару", s_go_count: "Түгендеуді сақтау", s_go_transfer: "Жөнелту", s_done: "Сақталды: {n}",
  s_leave: "Енгізілген сандар сақталмады. Сақтамай шығасыз ба?",
  h_at: "Қашан", h_kind: "Түрі", h_qty: "Саны", h_calc: "Есеп бойынша", h_diff: "Айырма", h_del: "өшіру", h_del_q: "Қозғалысты өшіру керек пе? Қалдық қайта есептеледі.", h_none: "Бұл кезеңде қозғалыс жоқ.", h_more: "Соңғы 1500 жол көрсетілді. Қысқа кезең таңдаңыз.", h_lock: "жүкқұжаттан",
  h_in: "Кіріс", h_ship_out: "Нүктеге жөнелту", h_ship_in: "Түсім", h_writeoff: "Есептен шығару", h_count: "Түгендеу", h_import: "Файлдан жүктеу", h_prod_in: "Цехте жасалды", h_prod_out: "Цехке кетті", h_tot: "{p} нүктесіне", h_from: "қоймадан",
  b_h: "Қоймаға сатып алу", b_h2: "«Норма бойынша»: қойма нормасына дейін қанша жетпейді. «Сатылым бойынша»: кеше барлық нүктеде қанша кетті.", b_c: "Жеткізу: {p}", b_c2: "Нүкте нормасына дейін қанша жетпейді.", b_no: "Бәрі қалыпты, ештеңе керек емес.", b_wa: "WhatsApp-қа жіберу", b_nosup: "Жеткізушісіз", b_only: "Тізімге «WhatsApp: иә» деген ингредиенттер кіреді.", b_left: "бар",
  i_sub: "Барлық нүктеге ортақ анықтамалық: техкарталар осыдан жиналады, қойма осымен жүреді.", i_sup: "Жеткізушілер", i_add: "Ингредиент қосу", i_name: "Атауы", i_name_ph: "мысалы, Тауық филесі", i_unit: "Өлшемі", i_min: "Ең аз қалдық", i_minall: "Ең аз қалдық (барлық нүктеге бірден)", i_supp: "Жеткізуші", i_nosup: "— таңдалмаған —", i_addb: "Қосу",
  i_g: "салмақ (кг, г)", i_ml: "көлем (л, мл)", i_pcs: "дана", i_hint: "Ең аз қалдық пен норма қойма мен әр нүкте үшін бөлек беріледі: кестенің үстінен орынды таңдаңыз. Одан төмен болса, қойма «аз» деп көрсетеді. Қойма нормасы: жеткізушіден қанша алу керек. Нүкте нормасы: нүктеде қанша болуы керек. Дайын тізім: «Қойма → Сатып алу және жеткізу».",
  i_ref: "Анықтамалық: {n}", i_refh: "Ең аз қалдық, норма және бастапқы қалдық «{p}» орны үшін. Бастапқы қалдық сақталғанда түгендеу болып жазылады.", i_all: "қалдықтарды бірден толтыру", i_clear: "Қалдықты тазалау", i_clear_q: "«{p}» орнындағы барлық қалдықты нөлдеу керек пе? Нөлдік түгендеу жазылады, оны қозғалыс тарихынан өшіруге болады.",
  i_norm: "Норма", i_buy: "Сатып алу", i_bn: "қойма нормасымен", i_bs: "сатылым бойынша", i_wa: "WhatsApp", i_yes: "иә", i_no: "жоқ", i_start: "Бастапқы қалдық", i_now: "қазір есеп бойынша", i_never: "қалдық әлі енгізілмеген", i_cards: "Техкарталарда", i_del: "алып тастау", i_del_q: "«{n}» анықтамалықтан алып тасталсын ба?", i_save: "Бәрін сақтау", i_saveh: "Тек өзгерген жолдар сақталады. Ең аз қалдық, норма және бастапқы қалдық «{p}» үшін.", i_nochg: "Өзгеріс жоқ", i_chg: "Өзгерген жол: {n}", i_find: "Ингредиент іздеу", i_pack: "қаптамада",
  c_sub: "Тағам құрамы: бір порцияға әр ингредиенттен қанша кетеді. Бір техкарта барлық нүктеде жұмыс істейді.", c_names: "Тағам атаулары", c_filled: "Толтырылған техкарта", c_of: "{b} ішінен {a}", c_cov: "30 күндік сатылымды қамтиды", c_covh: "сатылған порция саны бойынша", c_no: "Техкартасыз, бірақ сатылады", c_noh: "осылардан бастаңыз, олар тізімнің басында", c_find: "Тағам іздеу", c_all: "Барлығы", c_without: "Техкартасыз", c_with: "Толтырылған",
  c_cat: "Санат", c_pts: "Нүктелер", c_30: "30 күнде сатылды", c_card: "Техкарта", c_ingr: "{n} ингр.", c_none: "жоқ", c_edit: "Өзгерту", c_fillb: "Толтыру", c_nothing: "Ештеңе табылмады.", c_nopal: "Paloma кассасы қосылмаған: тек техкартасы бар тағамдар көрінеді.",
  c_norm: "Бір порцияның нормасы. Әр сатылымда осы мөлшер нүктеден шегеріледі.", c_back: "← Барлық техкарталар", c_comp: "1 порция құрамы", c_save: "Техкартаны сақтау", c_more: "Жол қосу", c_hint: "Ингредиентті алып тастау үшін «—» таңдаңыз. Барлық жолды тазаласаңыз, техкарта өшіріледі.", c_now: "Қазір техкартада", c_nowno: "Әзірге техкарта жоқ.", c_ch: "өзгертілді", c_menu: "Нүктелер мәзірінде", c_menuno: "Касса мәзірінде бұл тағам жоқ.", c_delq: "Барлық жол бос. Техкартаны өшіру керек пе?", c_saved: "Техкарта сақталды",
  n_sub: "Кассаларда бір тағам әртүрлі жазылған. Атауларды біріктіріңіз, техкарта мен сатылым ортақ болады.", n_h: "Қолмен біріктіру", n_a: "Бірінші", n_b: "Екінші", n_m: "Негізгі атау", n_go: "Біріктіру", n_sim: "Ұқсас атаулар", n_simno: "Ұқсас атау табылмады.", n_done: "Біріктірілген", n_var: "Нұсқалар", n_un: "бөлу", n_unq: "«{n}» бөлінсін бе? Тағам қайта жеке болады.", n_none: "Әзірге ештеңе біріктірілмеген.", n_ok: "Біріктірілді",
  w_h: "Қоймаға жазу", w_sub: "Хабарламаны сол күйінде жазыңыз не қойыңыз, жүкқұжат фотосын да қосуға болады. Сайт керек нүктеге өзі жазады.", w_ph: "28а қалдық: тауық 5 кг, лаваш 40\n13-ке жібердім қанат 20 кг\n28а келді: кола литр 20", w_photo: "📷 Фото", w_go: "Жазу", w_wait: "Оқып жатырмын…", w_log: "Соңғы хабарламалар", w_undo: "болдырмау", w_undoq: "Бұл жазбаны болдырмау керек пе?", w_undone: "күшін жойған", w_none: "Әзірге хабарлама жоқ.", w_files: "Фото: {n}",
  w_q1: "Не жеткізу керек", w_q4: "Қалдықтар", w_q2: "Есеп", w_q3: "Кем шыққаны", w_auto: "Топқа өзі жазсын", w_rem: "Қалдық туралы еске салу", w_sum: "Таңғы есеп", w_wk: "Дүйсенбіде есеппен бірге апталық кем шыққаны келеді.",
  w_link: "соңғы байланыс", w_grp: "WhatsApp тобы", w_grp_on: "Қосылған. Сайт хабарламаларды оқып, топта жауап береді.", w_grp_off: "Топ ашып, оған Green API-ге қосылған нөмірді қосыңыз да, осы жерден таңдаңыз.", w_grp_key: "Алдымен Render-де Green API кілттерін жазыңыз: GREEN_API_ID және GREEN_API_TOKEN.", w_pick: "Топты таңдау", w_grp_un: "Ажырату", w_grp_id: "немесе id жазыңыз: 120363…@g.us", w_save: "Қосу",
  o_sub: "Әр жеткізушінің WhatsApp тобына күніне бір рет сатып алу тізімі барады: қойма нормасына дейін не жетпейді.", o_auto: "Автожіберу", o_on: "қосулы", o_off: "өшірулі", o_ton: "Қосу", o_toff: "Өшіру",
  o_onq: "Автожіберуді қосу керек пе? Алдымен екінші сайтта (foodhousekz) өшіріңіз, әйтпесе жеткізушілер тапсырысты екі рет алады. Алғашқы тапсырыстар белгіленген уақытта кетеді, егер ол бүгін өтпеген болса.",
  o_onh: "Тапсырыстар көрсетілген уақытта өзі кетеді.", o_offh: "Қазір тапсырыстар өзі кетпейді. Екінші сайтта жіберуді өшіргеннен кейін ғана қосыңыз, әйтпесе жеткізушілер тапсырысты екі рет алады.",
  o_nokey: "WhatsApp әлі қосылмаған. Render-де Green API кілттерін жазыңыз: Environment → GREEN_API_ID және GREEN_API_TOKEN. Оларсыз тізімді көшіріп немесе өзіңіз жібере аласыз.",
  o_add: "Жеткізуші қосу", o_chat: "WhatsApp тобы (чат id)", o_time: "Уақыты", o_items: "Ингредиент", o_save: "Сақтау", o_del: "өшіру", o_delq: "«{n}» жеткізушісін өшіру керек пе?", o_last: "жіберілді", o_list: "Бүгінгі тапсырыс", o_listh: "Жеткізуші тобына осылай барады.", o_send: "Топқа жіберу", o_sendq: "Тапсырысты «{n}» тобына қазір жіберу керек пе?", o_again: "Бүгін «{n}» тапсырысы жіберілді деп белгіленген. Тағы жіберу керек пе?", o_copy: "Көшіру", o_copied: "Көшірілді", o_empty: "Бәрі қалыпты, тапсырыс керек емес.", o_rest: "Жеткізушісіз", o_resth: "«Ингредиенттерде» жеткізушіні таңдаңыз, бұл позициялар соның тапсырысына түседі.", o_sent: "Жіберілді",
  s_silent: "Касса жауап бермеді ({p}): бүгінгі сатылым онда әлі шегерілмеген.", s_err: "Касса қатемен жауап берді, сатылым толық болмауы мүмкін: ",
});

(() => {
  const S = {view: "all", place: "", p: "today", from: "", to: "", kind: "", hp: "30d", hf: "", ht: "", data: null, dirty: false, seq: 0};
  const C = {data: null, view: "list", key: "", f: "all", q: ""};
  const G = {place: "", q: ""};
  const UN = {g: ["kg", "g"], ml: ["l", "ml"], pcs: ["pcs"]};
  const T = (k, o) => nkT(k, o || {});
  const box = id => document.getElementById(id);

  // ---------- мелочи ----------
  const nfmt = (v, d) => (+v.toFixed(d)).toLocaleString("ru-RU");
  function q(v, u){           // 1 504 шт · 12,55 кг · 280 кг · 665 г
    if (v === null || v === undefined) return "—";
    const a = Math.abs(v), big = u !== "pcs" && a >= 1000, x = big ? a / 1000 : a, d = u === "pcs" ? 1 : big ? (x >= 100 ? 0 : 2) : 0;
    const s = nfmt(x, d); return (v < 0 && s !== "0" ? "−" : "") + s + " " + uName(big ? {g: "kg", ml: "l"}[u] : u);
  }
  const qc = (v, u) => `<span class="${v < 0 ? "neg0" : ""}">${q(v, u)}</span>`;
  const MON = {ru: "янв фев мар апр мая июн июл авг сен окт ноя дек", kk: "қаң ақп нау сәу мам мау шіл там қыр қаз қар жел"};
  const dm = d => `${+d.slice(8, 10)} ${MON[LANG].split(" ")[+d.slice(5, 7) - 1]}`;
  const dt = s => `${s.slice(8, 10)}.${s.slice(5, 7)}${s.length > 10 ? " " + s.slice(11, 16) : ""}`;
  const shift = n => { const d = new Date(todayISO() + "T12:00:00"); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10); };
  function range(p, f, to){ const a = todayISO(); return p === "yesterday" ? [shift(-1), shift(-1)] : p === "7d" ? [shift(-6), a] : p === "30d" ? [shift(-29), a] : p === "month" ? [a.slice(0, 8) + "01", a] : p === "dates" ? [f, to] : [a, a]; }
  const per = (a, b) => a === b ? dm(a) : `${dm(a)} — ${dm(b)}`;
  const opt = (v, l, on) => `<option value="${esc(v)}" ${on ? "selected" : ""}>${esc(l)}</option>`;
  const units = (u, sel) => UN[u].map(x => opt(x, uName(x), x === sel)).join("");
  const sk = n => `<div class="fbox" role="status" aria-label="${t("s_loading")}">${`<div class="sk"></div>`.repeat(n)}</div>`;
  const val = i => i.value.trim();
  let tt;
  function toast(txt, bad){ document.querySelector(".fh .toast")?.remove(); const e = document.createElement("div"); e.className = "toast" + (bad ? " bad" : ""); e.setAttribute("role", bad ? "alert" : "status"); e.textContent = txt;
    document.querySelector(".fh.on").appendChild(e); clearTimeout(tt); tt = setTimeout(() => e.remove(), bad ? 7000 : 3500); }
  async function act(btn, fn){ if (btn) btn.disabled = true; try { await fn(); } catch (e) { toast(e.message, true); } if (btn) btn.disabled = false; }
  const free = () => !S.dirty || confirm(t("s_leave"));
  const on = (root, sel, ev, f) => root.querySelectorAll(sel).forEach(e => e.addEventListener(ev, () => f(e)));

  function filters(st, allLabel){        // место + период
    const P = [["today", "p_today"], ["yesterday", "p_yesterday"], ["7d", "s_7"], ["30d", "s_30"], ["month", "s_month"]], [a, b] = range(st.p, st.f, st.t);
    return `<select class="in" data-place aria-label="${t("s_place")}">${allLabel ? opt("", t("s_all"), !st.place) : ""}${st.places.map(x => opt(x, x, x === st.place)).join("")}</select>
      ${P.map(([k, l]) => `<button class="pill ${st.p === k ? "on" : ""}" data-p="${k}">${t(l)}</button>`).join("")}<button class="pill ${st.p === "dates" ? "on" : ""}" data-dates>${t("s_dates")}</button>
      <span class="dates" ${st.p === "dates" ? "" : "hidden"}><input type="date" class="in" data-df max="${todayISO()}" value="${a}"> — <input type="date" class="in" data-dt max="${todayISO()}" value="${b}"><button class="pill" data-show>${t("s_show")}</button></span>`;
  }
  function bindFilters(root, set){
    on(root, "[data-place]", "change", e => set({place: e.value}));
    on(root, "[data-p]", "click", e => set({p: e.dataset.p}));
    on(root, "[data-dates]", "click", () => { const d = root.querySelector(".dates"); d.hidden = !d.hidden; });
    on(root, "[data-show]", "click", () => { const f = root.querySelector("[data-df]").value, to = root.querySelector("[data-dt]").value; if (f && to) set(f > to ? {p: "dates", f: to, t: f} : {p: "dates", f, t: to}); });
  }
  const warn = d => (d.silent.length ? `<div class="note">${esc(T("s_silent", {p: d.silent.join(", ")}))}</div>` : d.errors.length ? `<div class="note">${t("s_err")}${esc(d.errors[0])}</div>` : "") + (d.connected ? "" : `<div class="note">${t("dd_nopaloma")}</div>`);

  // ---------- СКЛАД ----------
  async function fetchStock(fresh){ const [a, b] = range(S.p, S.from, S.to), n = ++S.seq; const el = document.querySelector(".fh.on");
    if (el) el.inert = true;           // пока грузится, печатать в старую таблицу нельзя: ввод пропал бы при перерисовке
    try { const d = await bApi(`/api/wh?frm=${a}&to=${b}${fresh ? "&fresh=1" : ""}`); if (n === S.seq) S.data = d; return n === S.seq; } finally { if (el) el.inert = false; } }
  async function stock(o = {}){
    const root = box("stock"); S.dirty = false;
    if (S.view === "hist") return hist(); if (S.view === "buy") return buy(); if (S.view === "prod" || S.view === "ctl") return old();
    if (!S.data || o.load !== false) {
      if (!S.data) root.innerHTML = `<div class="fhead"><h1>${t("tab_stock")}</h1></div>` + sk(8);
      try { if (!await fetchStock(o.fresh)) return; } catch (e) { root.innerHTML = `<div class="note bad">${esc(e.message)}</div><button class="pill" id="sAgain">${t("s_refresh")}</button>`; $("#sAgain").onclick = () => stock(); return; }
    }
    if (S.view === "entry") return entry();
    S.place ? branch() : all();
  }
  function go(o){ if (!free()) return; S.dirty = false; const load = "p" in o || "from" in o; Object.assign(S, o); stock({load: load || !S.data}); window.scrollTo(0, 0); }
  function head(){
    const d = S.data, [a, b] = range(S.p, S.from, S.to);
    return `<div class="fhead"><div><h1>${t("tab_stock")}</h1><p class="sub">${esc(S.place || t("s_all"))} · ${t("s_use")} ${per(a, b)}${d.loaded ? ` · ${t("s_loaded")} ${dt(d.loaded)}` : ""}</p></div></div>
      <div class="pills"><button class="pill" id="sFresh">${t("s_refresh")}</button>${filters({places: d.places, place: S.place, p: S.p, f: S.from, t: S.to}, true)}</div>`;
  }
  const VIEWS = {receipt: "s_receipt", transfer: "s_transfer", writeoff: "s_writeoff", count: "s_count"};
  function links(){
    const wh = S.place === S.data.warehouse, k = !S.place ? [] : wh ? ["receipt", "transfer", "writeoff", "count"] : ["get", "writeoff", "count"];
    return `<div class="pills">${k.map((x, i) => `<button class="pill ${i ? "" : "dark"}" data-k="${x}">${x === "receipt" ? "+ " : ""}${t(x === "get" ? "s_get" : VIEWS[x])}</button>`).join("")}
      <button class="pill" data-v="hist">${t("s_hist")}</button><button class="pill" data-v="buy">${t("s_buy")}</button><button class="pill" data-v="ctl">${t("s_ctl")}</button>
      ${S.place && !wh ? "" : `<button class="pill" data-v="prod">${t("s_prod")}</button><button class="pill" id="imPick">${t("s_excel")}</button><input type="file" id="imFile" accept=".xlsx" hidden>`}</div>`;
  }
  function bindStock(root){
    bindFilters(root, o => go({...("place" in o ? {place: o.place} : {}), ...("p" in o ? {p: o.p, from: o.f || "", to: o.t || ""} : {})}));
    $("#sFresh").onclick = e => act(e.target, () => stock({fresh: true}));
    on(root, "[data-k]", "click", e => go({view: "entry", kind: e.dataset.k === "get" ? "transfer" : e.dataset.k, target: S.place === S.data.warehouse ? "" : S.place}));
    on(root, "[data-v]", "click", e => go({view: e.dataset.v}));
    if ($("#imPick")) { $("#imPick").onclick = () => $("#imFile").click(); $("#imFile").onchange = excel; }
  }
  function all(){
    const d = S.data, root = box("stock");
    root.innerHTML = head() + links() + warn(d) + `<div class="fbox" id="wBox"></div><div class="fbox"><h2>${t("s_byp")}</h2><p class="sub">${t("s_byp_h")}</p>
      ${d.items.length ? `<div class="tw"><table><thead><tr><th>${t("s_ing")}</th>${d.places.map(p => `<th class="r"><button class="lnk" data-open="${esc(p)}">${esc(p)}</button></th>`).join("")}<th class="r">${t("s_usedall")}</th></tr></thead>
      <tbody>${d.items.map(i => `<tr><td>${esc(i.name)}</td>${d.places.map(p => `<td class="r">${qc(d.cells[p][i.id].qty, i.unit)}</td>`).join("")}<td class="r b">${q(d.places.reduce((a, p) => a + d.cells[p][i.id].used, 0), i.unit)}</td></tr>`).join("")}</tbody></table></div>` : `<p class="sub">${t("iv_noitems")}</p>`}</div>` + noCard(d.no_card);
    bindStock(root); on(root, "[data-open]", "click", e => go({place: e.dataset.open})); bindFill(root); talkBox();
  }
  // «Написать складу»: то же, что группа WhatsApp, только на сайте
  const W = {text: "", files: [], reply: "", d: null};
  const wa = s => esc(s).replace(/\*([^*\n]+)\*/g, "<b>$1</b>");
  async function talkBox(){
    const b = $("#wBox"), draw = () => {
      if (!b.isConnected) return; const d = W.d;
      b.innerHTML = `<h2>${t("w_h")}</h2><p class="sub">${t("w_sub")}</p><textarea class="in" id="wText" rows="3" style="width:100%;height:auto;padding:10px 12px;margin:10px 0;resize:vertical" placeholder="${t("w_ph")}">${esc(W.text)}</textarea>
        <div class="pills" style="margin:0"><button class="pill dark" id="wGo">${t("w_go")}</button><button class="pill" id="wPick">${t("w_photo")}</button><input type="file" id="wFile" accept="image/jpeg,image/png,image/webp,application/pdf" multiple hidden>${[["что везти", "w_q1"], ["остатки", "w_q4"], ["сводка", "w_q2"], ["недостача", "w_q3"]].map(([c, l]) => `<button class="pill" data-say="${c}">${t(l)}</button>`).join("")}<span class="cap" id="wInfo">${W.files.length ? T("w_files", {n: W.files.length}) : ""}</span></div>
        ${W.reply ? `<div class="note" style="margin:12px 0 0;white-space:pre-line;${W.reply.startsWith("✅") || ["↩", "☀", "📉", "*", "🚚"].some(c => W.reply.startsWith(c)) ? "background:#0b2e24;color:#a7f3d0" : ""}" role="status">${wa(W.reply)}</div>` : ""}
        ${d ? `<details style="margin-top:12px"><summary class="sub">${t("w_log")}</summary>${d.log.map(m => `<div class="ln" style="align-items:flex-start"><span style="white-space:pre-line;min-width:0"><small>${dt(m.at)}${m.src === "wa" ? " · WhatsApp" : ""}</small>\n${esc((m.text || t("w_photo")).slice(0, 300))}\n<small style="white-space:pre-line">${wa(m.reply || "")}</small></span>${m.status === "done" ? `<button class="lnk dim" data-wundo="${esc(m.id)}">${t("w_undo")}</button>` : m.status === "undone" ? `<small>${t("w_undone")}</small>` : ""}</div>`).join("") || `<p class="sub">${t("w_none")}</p>`}</details>
        <details id="wGrp" style="margin-top:8px"><summary class="sub">${t("w_grp")}${d.group ? " ✓" : ""}</summary><p class="sub" style="margin:8px 0">${t(!d.connected ? "w_grp_key" : d.group ? "w_grp_on" : "w_grp_off")}</p>${!d.connected ? "" : d.group ? `<button class="pill" id="wOff">${t("w_grp_un")}</button> <small>${d.link.error ? `<span class="neg0">${esc(d.link.error)}</span>` : d.link.at ? `${t("w_link")} ${dt(d.link.at)}` : ""}</small><div class="pills" style="margin:12px 0 0"><label style="display:flex;gap:8px;align-items:center"><input type="checkbox" id="wOn" ${d.watch.on ? "checked" : ""}>${t("w_auto")}</label>${[["wRem", "w_rem", d.watch.remind], ["wSum", "w_sum", d.watch.summary]].map(([i, l, v]) => `<label class="f">${t(l)}<select class="in" id="${i}">${Array.from({length: 24}, (_, h) => opt(h, String(h).padStart(2, "0") + ":00", h === v)).join("")}</select></label>`).join("")}</div><p class="sub" style="margin-top:6px">${t("w_wk")}</p>` : `<div class="pills" style="margin:0"><button class="pill" id="wList">${t("w_pick")}</button><input class="in" id="wChat" style="flex:1 1 220px" placeholder="${t("w_grp_id")}"><button class="pill dark" id="wSet">${t("w_save")}</button></div>`}</details>` : ""}`;
      $("#wText").oninput = e => { W.text = e.target.value; };
      $("#wPick").onclick = () => $("#wFile").click(); $("#wFile").onchange = () => { W.files = [...$("#wFile").files].slice(0, 5); $("#wInfo").textContent = W.files.length ? T("w_files", {n: W.files.length}) : ""; };
      $("#wGo").onclick = e => act(e.target, async () => { const fd = new FormData(); fd.append("text", W.text); $("#wInfo").textContent = t("w_wait");
        try { for (const f of W.files) fd.append("files", await nkShrink(f), f.type === "application/pdf" ? "f.pdf" : "f.jpg");
          const r = await fetch("/api/talk", {method: "POST", body: fd}), j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(typeof j.detail === "string" ? j.detail : `${t("err_server")} (${r.status})`);
          W.reply = j.reply || "OK"; if (!W.reply.startsWith("⚠️")) { W.text = ""; W.files = []; } W.d = null; await stock(); } finally { if ($("#wInfo")) $("#wInfo").textContent = W.files.length ? T("w_files", {n: W.files.length}) : ""; } });
      on(b, "[data-wundo]", "click", e => { if (confirm(t("w_undoq"))) act(e, async () => { W.reply = (await bApi("/api/talk/undo", "POST", {id: e.dataset.wundo})).reply; W.d = null; await stock(); }); });
      on(b, "[data-say]", "click", e => { W.files = []; W.text = $("#wText").value = e.dataset.say; $("#wGo").click(); });
      ["wOn", "wRem", "wSum"].forEach(i => { if ($("#" + i)) $("#" + i).onchange = () => act(null, async () => { await bApi("/api/talk/watch", "POST", {on: $("#wOn").checked, remind: +$("#wRem").value, summary: +$("#wSum").value}); toast(t("b_saved")); }); });
      const set = chat => async () => { await bApi("/api/talk/group", "POST", {chat}); W.d = await bApi("/api/talk"); draw(); $("#wGrp").open = true; };
      if ($("#wOff")) $("#wOff").onclick = e => act(e.target, set(""));
      if ($("#wSet")) $("#wSet").onclick = e => act(e.target, () => set($("#wChat").value)());
      if ($("#wList")) $("#wList").onclick = e => act(e.target, async () => { const g = (await bApi("/api/talk/groups")).groups; $("#wChat").outerHTML = `<select class="in" id="wChat" style="flex:1 1 220px">${g.map(x => opt(x.id, x.name)).join("")}</select>`; });
    };
    draw(); if (!W.d) { try { W.d = await bApi("/api/talk"); } catch { return; } if ($("#wText") !== document.activeElement) draw(); }
  }
  function noCard(rows, p){
    rows = p ? rows.filter(x => x.by[p]).map(x => ({dish: x.dish, qty: x.by[p][0], net: x.by[p][1]})).sort((a, b) => b.net - a.net) : rows;
    return !rows.length ? "" : `<div class="fbox"><h2>${T("s_nocard", {n: rows.length})}</h2><p class="sub">${t("s_nocard_h")}</p><div class="tw"><table><thead><tr><th>${t("s_dish")}</th><th class="r">${t("s_sold")}</th><th class="r">${t("s_rev")}</th><th></th></tr></thead>
      <tbody>${rows.map(x => `<tr><td>${esc(x.dish)}</td><td class="r">${nfmt(x.qty, 1)}</td><td class="r">${fmt(x.net)} ₸</td><td class="r"><button class="lnk" data-fill="${esc(x.dish)}">${t("s_fill")}</button></td></tr>`).join("")}</tbody></table></div></div>`;
  }
  const bindFill = root => on(root, "[data-fill]", "click", e => openCard(e.dataset.fill));
  function branch(){
    const d = S.data, root = box("stock"), rows = d.items.map(i => ({i, c: d.cells[S.place][i.id]})), bad = rows.filter(r => r.c.status === "minus" || r.c.status === "low"), none = rows.filter(r => r.c.status === "none"), nm = x => x.map(r => esc(r.i.name)).join(", ");
    root.innerHTML = head() + links() + warn(d) + `<div class="two" style="margin-bottom:16px"><div class="fbox" style="margin:0"><h2>${T("s_att", {n: bad.length})}</h2><p style="margin:6px 0">${bad.map(r => `${esc(r.i.name)} (${q(r.c.qty, r.i.unit)})`).join(", ") || t("s_att0")}</p>${bad.length ? `<p class="sub">${t("s_att_h")}</p>` : ""}</div>
        <div class="fbox" style="margin:0"><h2>${T("s_empty", {n: none.length})}</h2><p class="sub" style="margin-top:6px">${none.length ? t("s_empty_h") : t("s_empty0")}</p>${none.length ? `<details style="margin-top:6px"><summary class="sub">${t("s_show")}</summary>${nm(none)}</details>` : ""}</div></div>
      <div class="fbox"><h2>${t("s_left")}</h2><p class="sub">${t("s_left_h")}</p><div class="tw"><table><thead><tr><th>${t("s_ing")}</th><th class="r">${t("s_qty")}</th><th>${t("s_status")}</th><th class="r">${t("s_days")}</th><th class="r">${t("s_used")}</th><th>${t("s_last")}</th><th class="r">${t("s_in")}</th><th class="r">${t("s_out")}</th><th class="r">${t("s_sale")}</th></tr></thead>
      <tbody>${rows.map(({i, c}) => { const u = i.unit, no = c.status === "none"; return `<tr><td>${esc(i.name)}</td><td class="r b">${qc(c.qty, u)}</td><td><span class="st ${c.status}">${t("s_" + c.status)}</span></td><td class="r">${c.days === null ? "—" : c.days >= 60 ? "60+ " + t("s_d") : c.days + " " + t("s_d")}</td><td class="r">${q(c.used, u)}</td>
        <td>${no ? "—" : c.at ? `${dt(c.at)} · ${q(c.fact, u)}` : T("s_since", {d: dt(c.since || todayISO())})}</td><td class="r">${no ? "—" : q(c.inn, u)}</td><td class="r">${no ? "—" : q(c.out, u)}</td><td class="r">${no ? "—" : q(c.sold, u)}</td></tr>`; }).join("")}</tbody></table></div></div>` + noCard(d.no_card, S.place);
    bindStock(root); bindFill(root);
  }

  // приход, списание, инвентаризация, отгрузка: все ингредиенты списком
  function entry(){
    const d = S.data, root = box("stock"), k = S.kind, tr = k === "transfer", from = tr ? d.warehouse : S.place, cnt = k === "count";
    root.innerHTML = `<div class="fhead"><div><h1>${t(VIEWS[k])}${tr ? "" : ` · ${esc(S.place)}`}</h1><p class="sub">${t(`s_${k}_h`)}</p></div><button class="pill" id="eBack">${t("s_back")}</button></div>
      <div class="fbox"><div class="pills" style="margin:0;align-items:flex-end;gap:12px">${tr ? `<label class="f">${t("s_to")}<select class="in" id="eTo">${d.points.map(p => opt(p, p, p === S.target)).join("")}</select></label>` : ""}
        ${cnt ? "" : `<label class="f">${t("s_when")}<input type="date" class="in" id="eDay" max="${todayISO()}" value="${todayISO()}"></label>`}<label class="f" style="flex:1 1 220px">${t("s_note")}<input class="in" id="eNote" placeholder="${k === "receipt" || tr ? t("s_note_ph") : ""}"></label></div></div>
      <div class="fbox"><input class="in" id="eFind" style="width:100%;margin-bottom:6px" placeholder="${t("i_find")}">${d.items.map(i => { const c = d.cells[from][i.id]; return `<div class="erow" data-id="${i.id}" data-n="${esc(i.name.toLowerCase())}"><span>${esc(i.name)}</span><span class="cap ${c.qty < 0 ? "neg0" : ""}">${t(tr ? "s_onwh" : "s_calc")} ${q(c.qty, i.unit)}</span>
        <span class="qu"><input class="in eq" inputmode="decimal" autocomplete="off" placeholder="${t("s_many")}" aria-label="${esc(i.name)}"><select class="in eu" aria-label="${t("i_unit")}">${units(i.unit)}</select>${k === "receipt" ? `<input class="in ep" inputmode="decimal" autocomplete="off" placeholder="${t("s_price")}" aria-label="${esc(i.name)}, ${t("s_price")}">` : ""}</span></div>`; }).join("")}
        <div class="bar"><button class="pill dark" id="eGo">${t("s_go_" + k)}</button>${tr ? `<span class="cap">${t("s_over")}</span>` : ""}</div></div>`;
    $("#eBack").onclick = () => go({view: "all"});
    $("#eFind").oninput = e => { const s = val(e.target).toLowerCase(); root.querySelectorAll(".erow").forEach(r => r.hidden = !!s && !r.dataset.n.includes(s)); root.querySelectorAll(".erow").forEach(r => r.style.display = r.hidden ? "none" : ""); };
    on(root, ".eq,.ep", "input", () => { S.dirty = true; });
    $("#eGo").onclick = e => act(e.target, async () => {
      const lines = [...root.querySelectorAll(".erow")].map(r => ({id: +r.dataset.id, qty: val(r.querySelector(".eq")), unit: r.querySelector(".eu").value, price: r.querySelector(".ep") ? val(r.querySelector(".ep")) : ""})).filter(l => l.qty !== "");
      const body = {kind: k, place: S.place, to: tr ? $("#eTo").value : undefined, day: cnt ? "" : $("#eDay").value, note: $("#eNote").value, lines};
      const r = await bApi(tr ? "/api/wh/transfer" : "/api/wh/entry", "POST", body);
      S.dirty = false; S.view = "all"; await stock(); window.scrollTo(0, 0); toast(T("s_done", {n: r.n})); });
  }

  async function hist(){
    const root = box("stock"), [a, b] = range(S.hp, S.hf, S.ht);
    if (!S.data) { try { await fetchStock(); } catch (e) { root.innerHTML = `<div class="note bad">${esc(e.message)}</div>`; return; } }
    const top = `<div class="fhead"><div><h1>${t("s_hist")}</h1><p class="sub">${esc(S.place || t("s_all"))} · ${per(a, b)}</p></div><button class="pill" id="eBack">${t("s_back")}</button></div><div class="pills">${filters({places: S.data.places, place: S.place, p: S.hp, f: S.hf, t: S.ht}, true)}</div>`;
    const bind = () => { $("#eBack").onclick = () => go({view: "all"}); bindFilters(root, o => { if ("place" in o) S.place = o.place; if ("p" in o) Object.assign(S, {hp: o.p, hf: o.f || "", ht: o.t || ""}); hist(); }); };
    const n = ++S.seq; root.innerHTML = top + sk(8); bind();
    let d; try { d = await bApi(`/api/wh/history?place=${encodeURIComponent(S.place)}&frm=${a}&to=${b}`); } catch (e) { root.innerHTML = top + `<div class="note bad">${esc(e.message)}</div>`; bind(); return; }
    if (n !== S.seq || S.view !== "hist") return;
    const cls = {in: "ok", ship_in: "ok", prod_in: "ok", ship_out: "low", writeoff: "minus", prod_out: "low"};
    const sg = (v, u) => (v > 0 ? "+" : "") + q(v, u);
    root.innerHTML = top + (d.more ? `<div class="note">${t("h_more")}</div>` : "") + `<div class="fbox">${d.rows.length ? `<div class="tw" style="margin:0"><table><thead><tr><th>${t("h_at")}</th><th>${t("h_kind")}</th>${S.place ? "" : `<th>${t("s_place")}</th>`}<th>${t("s_ing")}</th><th class="r">${t("h_qty")}</th><th class="r">${t("h_calc")}</th><th class="r">${t("h_diff")}</th><th>${t("s_note")}</th><th></th></tr></thead>
      <tbody>${d.rows.map(r => { const c = r.fact !== null; return `<tr><td style="white-space:nowrap">${dt(r.at)}</td><td><span class="st ${cls[r.kind] || "none"}">${t("h_" + r.kind)}</span>${r.other ? `<br><small>${r.kind === "ship_out" ? esc(T("h_tot", {p: r.other})) : t("h_from")}</small>` : ""}</td>${S.place ? "" : `<td>${esc(r.loc)}</td>`}<td>${esc(r.name)}</td>
        <td class="r b">${c ? q(r.fact, r.unit) : sg(r.qty, r.unit)}</td><td class="r">${c ? q(r.fact - r.qty, r.unit) : ""}</td><td class="r">${c ? (Math.abs(r.qty) < 1e-6 ? "0" : `<span class="${r.qty < 0 ? "neg0" : ""}">${sg(r.qty, r.unit)}</span>`) : ""}</td><td>${esc(r.note)}</td><td class="r">${r.lock ? `<small>${t("h_lock")}</small>` : `<button class="lnk dim" data-del="${r.id}">${t("h_del")}</button>`}</td></tr>`; }).join("")}</tbody></table></div>` : `<p class="sub">${t("h_none")}</p>`}</div>`;
    bind(); on(root, "[data-del]", "click", e => { if (confirm(t("h_del_q"))) act(e, async () => { await bApi("/api/wh/moves/" + e.dataset.del, "DELETE"); S.data = null; const y = scrollY; await hist(); scrollTo(0, y); }); });
  }

  async function buy(){
    const root = box("stock"), top = `<div class="fhead"><div><h1>${t("s_buy")}</h1><p class="sub">${t("b_only")}</p></div><button class="pill" id="eBack">${t("s_back")}</button></div>`, n = ++S.seq;
    root.innerHTML = top + sk(6); const back = () => { $("#eBack").onclick = () => go({view: "all"}); }; back();
    let d; try { d = await bApi("/api/wh/buy"); } catch (e) { root.innerHTML = top + `<div class="note bad">${esc(e.message)}</div>`; return back(); }
    if (n !== S.seq || S.view !== "buy") return;
    const by = {}; d.buy.forEach(x => (by[x.supplier || t("b_nosup")] ??= []).push(x));
    const ln = x => `<div class="ln"><span>${esc(x.name)}${x.left !== undefined ? ` <small>${t("b_left")} ${q(x.left, x.unit)}</small>` : x.by === "sales" ? ` <small>${t("i_bs")}</small>` : ""}</span><b>${q(x.qty, x.unit)}</b></div>`;
    const card = (h, sub, rows, i) => `<div class="fbox"><div class="fhead" style="margin:0 0 8px"><div><h2>${esc(h)}</h2><p class="sub">${sub}</p></div>${rows ? `<button class="pill dark" data-wa="${i}">${t("b_wa")}</button>` : ""}</div>${rows || `<p>${t("b_no")}</p>`}</div>`;
    const txt = [`🛒 ${t("b_h")} — ${dmy(todayISO())}\n` + Object.entries(by).map(([s, r]) => `\n${s}:\n` + r.map(x => `- ${x.name}: ${q(x.qty, x.unit)}`).join("\n")).join("\n")];
    let h = card(t("b_h"), t("b_h2"), Object.entries(by).map(([s, r]) => `<h2 style="margin:14px 0 2px">${esc(s)}</h2>` + r.map(ln).join("")).join(""), 0);
    Object.entries(d.carry).forEach(([p, r]) => { txt.push(`🚚 ${T("b_c", {p})} — ${dmy(todayISO())}\n` + r.map(x => `- ${x.name}: ${q(x.qty, x.unit)}`).join("\n")); h += card(T("b_c", {p}), t("b_c2"), r.map(ln).join(""), txt.length - 1); });
    root.innerHTML = top + h; back(); on(root, "[data-wa]", "click", e => sendWA(txt[+e.dataset.wa]));
  }

  // цех и контроль — прежние экраны
  async function old(){
    const root = box("stock"); invTab = S.view;
    root.innerHTML = `<div class="fhead"><h1>${t(S.view === "ctl" ? "s_ctl" : "s_prod")}</h1><button class="pill" id="eBack">${t("s_back")}</button></div><div id="invMsg" style="margin-bottom:8px"></div><div id="invBox">${sk(5)}</div>`;
    $("#eBack").onclick = () => { S.data = null; go({view: "all"}); };
    try { await invApi("/api/inv"); if ($("#invBox")) renderInv(); } catch (e) { $("#invBox").innerHTML = `<div class="note bad">${esc(e.message)}</div>`; }
  }
  async function excel(){
    const f = $("#imFile").files[0]; $("#imFile").value = ""; if (!f) return;
    const send = async g => { const fd = new FormData(); fd.append("file", f); fd.append("go", g); const r = await fetch("/api/inv/import", {method: "POST", body: fd}), d = await r.json().catch(() => ({}));
      if (!r.ok) throw new Error(typeof d.detail === "string" ? d.detail : `${t("err_server")} (${r.status})`); return d; };
    act($("#imPick"), async () => { const p = (await send(0)).plan;
      if (confirm(nkT("im_q", {d: dmy(p.day), a: p.items_new, b: p.items_old, c: p.dishes_new, e: p.dishes_old}))) { await send(1); C.data = null; await stock(); toast(nkT("im_ok", {a: p.items_new + p.items_old, c: p.dishes_new + p.dishes_old}).replace("✅ ", "")); } });
  }

  // ---------- ИНГРЕДИЕНТЫ ----------
  async function ingr(o = {}){
    const root = box("ingr"); S.dirty = false; if (G.view === "sup") return supPage();
    if (!S.data) root.innerHTML = `<div class="fhead"><h1>${t("tab_ingr")}</h1></div>` + sk(8);
    if (o.load !== false || !S.data) { try { if (!await fetchStock()) return; } catch (e) { root.innerHTML = `<div class="note bad">${esc(e.message)}</div>`; return; } }
    const d = S.data; if (!d.places.includes(G.place)) G.place = d.warehouse;
    const p = G.place, wh = p === d.warehouse, big = {g: "kg", ml: "l", pcs: "pcs"}, inU = (v, u) => v ? String(+(v / (u === "pcs" ? 1 : 1000)).toFixed(3)).replace(".", ",") : "";
    const sup = s => `<option value="">${t("i_nosup")}</option>` + d.suppliers.map(x => opt(x, x, x === s)).join("");
    const qu = (k, v, u, l) => `<span class="qu"><input class="in" data-f="${k}" inputmode="decimal" autocomplete="off" value="${v}" aria-label="${esc(l)}"><select class="in" data-u="${k}" aria-label="${t("i_unit")}">${units(u)}</select></span>`;
    root.innerHTML = `<div class="fhead"><div><h1>${t("tab_ingr")}</h1><p class="sub">${t("i_sub")}</p></div><button class="pill" id="iSup">${t("i_sup")}</button></div>
      <div class="fbox"><h2>${t("i_add")}</h2><div class="addf"><label class="f wide">${t("i_name")}<input class="in" id="aName" placeholder="${t("i_name_ph")}"></label><label class="f">${t("i_unit")}<select class="in" id="aUnit">${["g", "ml", "pcs"].map(u => opt(u, t("i_" + u))).join("")}</select></label>
        <div><label class="f" for="aMin">${t("i_minall")}</label><span class="qu" style="margin-top:5px"><input class="in" id="aMin" inputmode="decimal"><select class="in" id="aMinU" aria-label="${t("i_unit")}">${units("g")}</select></span></div><label class="f">${t("i_supp")}<select class="in" id="aSup">${sup("")}</select></label><button class="pill dark" id="aGo">${t("i_addb")}</button></div><p class="sub">${t("i_hint")}</p></div>
      <div class="fbox"><h2>${T("i_ref", {n: d.items.length})}</h2><p class="sub">${esc(T("i_refh", {p}))}</p><div class="pills" style="margin:10px 0 0"><span class="sub">${t("s_place")}:</span>${d.places.map(x => `<button class="pill ${x === p ? "on" : ""}" data-pl="${esc(x)}">${esc(x)}</button>`).join("")}<button class="lnk" id="iAll">${t("i_all")}</button><button class="pill" id="iClear">${t("i_clear")}</button><input class="in" id="iFind" style="flex:1 1 180px;max-width:280px" placeholder="${t("i_find")}" value="${esc(G.q)}"></div>
      <div class="tw"><table class="stack"><thead><tr><th>${t("i_name")}</th><th>${t("i_unit")}</th><th>${t("i_min")}</th><th>${t("i_norm")}</th>${wh ? `<th>${t("i_supp")}</th><th>${t("i_buy")}</th><th>${t("i_wa")}</th>` : ""}<th>${t("i_start")}</th><th class="r">${t("i_cards")}</th><th></th></tr></thead>
      <tbody>${d.items.map(i => { const c = d.cells[p][i.id], u = i.unit, L = k => `data-l="${esc(t(k))}"`; return `<tr data-id="${i.id}" data-n="${esc(i.name.toLowerCase())}"><td class="nm"><input class="in" data-f="name" value="${esc(i.name)}" aria-label="${t("i_name")}"></td><td ${L("i_unit")} style="white-space:nowrap"><span>${t("i_" + u)}<small>${t("i_pack")}</small>${qu("pack", inU(i.pack, u), u, t("i_pack"))}</span></td>
        <td ${L("i_min")}>${qu("min", inU(c.min, u), u, t("i_min"))}</td><td ${L("i_norm")}>${qu("norm", inU(c.norm, u), u, t("i_norm"))}</td>
        ${wh ? `<td ${L("i_supp")}><select class="in" data-f="supplier" aria-label="${t("i_supp")}">${sup(i.supplier)}</select></td><td ${L("i_buy")}><select class="in" data-f="buy" aria-label="${t("i_buy")}">${opt("norm", t("i_bn"), i.buy === "norm")}${opt("sales", t("i_bs"), i.buy === "sales")}</select></td><td ${L("i_wa")}><select class="in" data-f="wa" aria-label="${t("i_wa")}">${opt("1", t("i_yes"), i.wa)}${opt("", t("i_no"), !i.wa)}</select></td>` : ""}
        <td ${L("i_start")}><span>${qu("start", "", u, t("i_start"))}<small>${c.qty === null ? t("i_never") : `${t("i_now")} ${q(c.qty, u)}`}</small></span></td><td class="r" ${L("i_cards")}>${i.cards || "—"}</td><td class="r" data-l=""><button class="lnk dim" data-rm="${i.id}">${t("i_del")}</button></td></tr>`; }).join("")}</tbody></table></div>
      <div class="bar"><button class="pill dark" id="iSave">${t("i_save")}</button><span class="cap" id="iInfo">${esc(T("i_saveh", {p}))}</span></div></div>`;
    const rows = [...root.querySelectorAll("tr[data-id]")], F = tr => [...tr.querySelectorAll("[data-f],[data-u]")];
    F({querySelectorAll: s => root.querySelectorAll("tr[data-id] :is([data-f],[data-u])")}).forEach(e => e.dataset.was = e.value);
    const ch = (tr, k) => { const a = tr.querySelector(`[data-f="${k}"]`), b = tr.querySelector(`[data-u="${k}"]`); return a && (a.value !== a.dataset.was || (b && val(a) !== "" && b.value !== b.dataset.was)); };
    const KEYS = ["name", "pack", "min", "norm", "supplier", "buy", "wa", "start"], changed = () => rows.map(tr => { const o = {id: +tr.dataset.id}; let n = 0; KEYS.forEach(k => { if (!ch(tr, k)) return; n++; const a = tr.querySelector(`[data-f="${k}"]`), b = tr.querySelector(`[data-u="${k}"]`); o[k] = k === "wa" ? !!a.value : val(a); if (b) o[k + "_unit"] = b.value; }); return n ? o : null; }).filter(Boolean);
    const upd = () => { const n = changed().length; S.dirty = n > 0; $("#iInfo").textContent = n ? T("i_chg", {n}) : T("i_saveh", {p}); };
    on(root, "tr[data-id] :is([data-f],[data-u])", "input", upd);
    const find = () => { G.q = val($("#iFind")); const s = G.q.toLowerCase(); rows.forEach(r => r.style.display = !s || r.dataset.n.includes(s) ? "" : "none"); }; $("#iFind").oninput = find; find();
    on(root, "[data-pl]", "click", e => { if (free()) { G.place = e.dataset.pl; const y = scrollY; ingr({load: false}); scrollTo(0, y); } });
    $("#iSave").onclick = e => act(e.target, async () => { const r = changed(); if (!r.length) return toast(t("i_nochg")); const x = await bApi("/api/wh/items", "PUT", {place: p, rows: r}); C.data = null; const y = scrollY; await ingr(); scrollTo(0, y); toast(T("s_done", {n: x.n})); });
    $("#aUnit").onchange = e => { $("#aMinU").innerHTML = units(e.target.value); };
    $("#aGo").onclick = e => { if (free()) act(e.target, async () => { const n = val($("#aName")); await bApi("/api/wh/items", "POST", {name: n, unit: $("#aUnit").value, min: val($("#aMin")), min_unit: $("#aMinU").value, supplier: $("#aSup").value}); C.data = null; await ingr(); toast(T("s_done", {n})); }); };
    on(root, "[data-rm]", "click", e => { const i = d.items.find(x => x.id == e.dataset.rm); if (free() && confirm(T("i_del_q", {n: i.name}))) act(e, async () => { await bApi("/api/wh/items/" + i.id, "DELETE"); C.data = null; const y = scrollY; await ingr(); scrollTo(0, y); }); });
    $("#iClear").onclick = e => { if (free() && confirm(T("i_clear_q", {p}))) act(e.target, async () => { const r = await bApi("/api/wh/clear", "POST", {place: p}); await ingr(); toast(T("s_done", {n: r.n})); }); };
    $("#iAll").onclick = () => { if (!free()) return; S.dirty = false; Object.assign(S, {view: "entry", kind: "count", place: p, jump: true}); document.querySelector('nav [data-tab="stock"]').click(); };
    $("#iSup").onclick = () => { if (!free()) return; S.dirty = false; G.view = "sup"; ingr(); scrollTo(0, 0); };
  }

  // поставщики: группы WhatsApp, время и заказ «до нормы склада»
  async function supPage(){
    const root = box("ingr"), top = `<div class="fhead"><div><h1>${t("i_sup")}</h1><p class="sub">${t("o_sub")}</p></div><button class="pill" id="oBack">← ${t("tab_ingr")}</button></div>`;
    const back = () => { $("#oBack").onclick = () => { if (free()) { G.view = ""; ingr(); } }; };
    if (!root.querySelector("#oAdd")) { root.innerHTML = top + sk(6); back(); }
    let d; root.inert = true; try { d = await bApi("/api/supply"); } catch (e) { root.innerHTML = top + `<div class="note bad">${esc(e.message)}</div>`; back(); return; } finally { root.inert = false; }
    if (G.view !== "sup") return;
    const hrs = h => Array.from({length: 24}, (_, i) => opt(i, String(i).padStart(2, "0") + ":00", i === h)).join("");
    root.innerHTML = top + (d.connected ? "" : `<div class="note">${t("o_nokey")}</div>`) + (d.error ? `<div class="note bad">${esc(d.error)}</div>` : "") + `
      <div class="fbox"><div class="fhead" style="margin:0"><div><h2>${t("o_auto")}: <span class="st ${d.auto ? "ok" : "none"}">${t(d.auto ? "o_on" : "o_off")}</span></h2><p class="sub">${t(d.auto ? "o_onh" : "o_offh")}</p></div><button class="pill ${d.auto ? "" : "dark"}" id="oAuto" ${d.connected || d.auto ? "" : "disabled"}>${t(d.auto ? "o_toff" : "o_ton")}</button></div></div>
      <div class="fbox"><h2>${t("i_sup")}: ${d.suppliers.length}</h2><div class="tw"><table class="stack"><thead><tr><th>${t("i_name")}</th><th>${t("o_chat")}</th><th>${t("o_time")}</th><th class="r">${t("o_items")}</th><th></th></tr></thead>
        <tbody>${d.suppliers.map((s, n) => `<tr data-n="${n}"><td class="nm"><input class="in" data-k="name" value="${esc(s.name)}" aria-label="${t("i_name")}"></td><td data-l="WhatsApp"><input class="in" data-k="chat" style="width:250px;max-width:100%" value="${esc(s.chat)}" placeholder="120363…@g.us" aria-label="${t("o_chat")}"></td><td data-l="${t("o_time")}"><span><select class="in" data-k="hour" aria-label="${t("o_time")}">${hrs(s.hour)}</select>${s.sent_at ? `<small>${t("o_last")} ${dt(s.sent_at)}</small>` : ""}${s.error ? `<small class="neg0" style="white-space:normal">${esc(s.error)}</small>` : ""}</span></td><td class="r" data-l="${t("o_items")}">${s.items}</td><td class="r" data-l=""><button class="pill" data-save>${t("o_save")}</button> <button class="lnk dim" data-del>${t("o_del")}</button></td></tr>`).join("")}</tbody></table></div>
        <h2 style="margin:18px 0 0">${t("o_add")}</h2><div class="pills" id="oAdd" style="margin:10px 0 0"><input class="in" id="nName" style="flex:1 1 160px" placeholder="${t("i_name")}" aria-label="${t("i_name")}"><input class="in" id="nChat" style="flex:1 1 220px" placeholder="120363…@g.us" aria-label="${t("o_chat")}"><select class="in" id="nHour" aria-label="${t("o_time")}">${hrs(8)}</select><button class="pill dark" id="nAdd">${t("i_addb")}</button></div></div>
      <div class="fhead"><div><h2>${t("o_list")}</h2><p class="sub">${t("o_listh")}</p></div></div><div class="two">${d.suppliers.map((s, n) => `<div class="fbox" style="margin:0"><h2>${esc(s.name)}</h2>${s.text ? `<p style="white-space:pre-line;margin:10px 0">${esc(s.text).replace(/\*([^*\n]+)\*/g, "<b>$1</b>")}</p><div class="pills" style="margin:0"><button class="pill dark" data-send="${n}" ${d.connected && s.chat ? "" : "disabled"}>${t("o_send")}</button><button class="pill" data-copy="${n}">${t("o_copy")}</button><button class="pill" data-own="${n}">WhatsApp</button></div>` : `<p class="sub" style="margin-top:8px">${t("o_empty")}</p>`}</div>`).join("")}
        ${d.rest ? `<div class="fbox" style="margin:0"><h2>${t("o_rest")}</h2><p class="sub">${t("o_resth")}</p><p style="white-space:pre-line;margin:10px 0">${esc(d.rest).replace(/\*([^*\n]+)\*/g, "<b>$1</b>")}</p></div>` : ""}</div>`;
    back(); const again = msg => supPage().then(() => msg && toast(msg));
    on(root, "tr [data-k]", "input", () => { S.dirty = true; });
    on(root, "[data-save]", "click", e => act(e, async () => { const r = e.closest("tr"), g = k => r.querySelector(`[data-k="${k}"]`).value; await bApi("/api/supply/supplier", "PUT", {old: d.suppliers[r.dataset.n].name, name: g("name"), chat: g("chat"), hour: +g("hour")}); S.dirty = false; S.data = null; await again(t("b_saved")); }));
    on(root, "[data-del]", "click", e => { const n = d.suppliers[e.closest("tr").dataset.n].name; if (confirm(T("o_delq", {n}))) act(e, async () => { await bApi("/api/supply/remove", "POST", {name: n}); S.data = null; await again(); }); });
    $("#nAdd").onclick = e => act(e.target, async () => { await bApi("/api/supply/supplier", "PUT", {name: $("#nName").value, chat: $("#nChat").value, hour: +$("#nHour").value}); S.data = null; await again(t("b_saved")); });
    $("#oAuto").onclick = e => { if (d.auto || confirm(t("o_onq"))) act(e.target, async () => { await bApi("/api/supply/auto", "POST", {on: !d.auto}); await again(); }); };
    on(root, "[data-send]", "click", e => { const s = d.suppliers[e.dataset.send]; if (confirm(T(s.sent_day === d.today ? "o_again" : "o_sendq", {n: s.name}))) act(e, async () => { await bApi("/api/supply/send", "POST", {name: s.name}); await again(t("o_sent")); }); });
    on(root, "[data-copy]", "click", async e => { if (await copyText(d.suppliers[e.dataset.copy].text)) toast(t("o_copied")); });
    on(root, "[data-own]", "click", e => sendWA(d.suppliers[e.dataset.own].text));
  }

  // ---------- ТЕХКАРТЫ ----------
  function openCard(name){ C.view = "card"; C.jump = true; C.key = name; C.from = "stock"; document.querySelector('nav [data-tab="cards"]').click(); window.scrollTo(0, 0); }
  async function cards(o = {}){
    const root = box("cards"); S.dirty = false;
    if (!C.data) root.innerHTML = `<div class="fhead"><h1>${t("tab_cards")}</h1></div>` + sk(8);
    if (o.load !== false || !C.data) { root.inert = true; try { C.data = await bApi("/api/cards"); root.inert = false; } catch (e) { root.inert = false; root.innerHTML = `<div class="note bad">${esc(e.message)}</div>`; return; } }
    C.view === "card" ? card() : C.view === "names" ? names() : cardList();
  }
  const show = v => { if (!free()) return; Object.assign(C, v); cards({load: false}); window.scrollTo(0, 0); };
  function cardList(){
    const d = C.data, root = box("cards"), D = d.dishes, w = D.filter(x => x.card), no = D.filter(x => !x.card && x.qty > 0), cat = D.some(x => x.cat);
    root.innerHTML = `<div class="fhead"><div><h1>${t("tab_cards")}</h1><p class="sub">${t("c_sub")}</p></div><div class="pills" style="margin:0"><button class="pill" id="cNames">${t("c_names")}</button><button class="pill" id="cIng">${t("tab_ingr")}</button></div></div>
      ${d.connected ? d.errors.length ? `<div class="note">${t("s_err")}${esc(d.errors[0])}</div>` : "" : `<div class="note">${t("c_nopal")}</div>`}
      <div class="two" style="grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));margin-bottom:16px">${[[t("c_filled"), T("c_of", {a: w.length, b: D.length}), ""], [t("c_cov"), d.covered === null ? "—" : Math.round(d.covered) + " %", t("c_covh")], [t("c_no"), no.length, no.length ? t("c_noh") : ""]].map(([a, b, c]) => `<div class="fbox stat" style="margin:0"><span class="cap">${a}</span><b>${b}</b><span class="cap">${c}</span></div>`).join("")}</div>
      <div class="fbox"><div class="pills" style="margin:0"><input class="in" id="cFind" style="flex:1 1 220px;max-width:360px" placeholder="${t("c_find")}" value="${esc(C.q)}">${[["all", "c_all"], ["no", "c_without"], ["yes", "c_with"]].map(([k, l]) => `<button class="pill ${C.f === k ? "on" : ""}" data-f="${k}">${t(l)}</button>`).join("")}</div><div id="cBody"></div></div>`;
    const body = () => { const s = C.q.toLowerCase(), r = D.filter(x => (C.f === "all" || (C.f === "yes") === !!x.card) && (!s || x.names.some(n => n.toLowerCase().includes(s)) || x.dish.toLowerCase().includes(s)));
      $("#cBody").innerHTML = !r.length ? `<p class="sub" style="margin-top:14px">${t("c_nothing")}</p>` : `<div class="tw"><table><thead><tr><th>${t("s_dish")}</th>${cat ? `<th>${t("c_cat")}</th>` : ""}<th>${t("c_pts")}</th><th class="r">${t("c_30")}</th><th>${t("c_card")}</th><th></th></tr></thead><tbody>${r.map(x => `<tr><td>${esc(x.dish)}</td>${cat ? `<td>${esc(x.cat)}</td>` : ""}<td>${d.points.filter(p => x.menu[p]).map(p => esc(p.replace(/ Food house/i, ""))).join(", ") || "—"}</td><td class="r">${nfmt(x.qty, 1)}</td><td><span class="st ${x.card ? "ok" : "none"}">${x.card ? T("c_ingr", {n: x.card.ing.length}) : t("c_none")}</span></td><td class="r"><button class="lnk" data-c="${esc(x.dish)}">${t(x.card ? "c_edit" : "c_fillb")}</button></td></tr>`).join("")}</tbody></table></div>`;
      on(root, "[data-c]", "click", e => { C.from = ""; show({view: "card", key: e.dataset.c}); }); };
    body(); $("#cFind").oninput = e => { C.q = val(e.target); body(); };
    on(root, ".pill[data-f]", "click", e => { C.f = e.dataset.f; root.querySelectorAll(".pill[data-f]").forEach(b => b.classList.toggle("on", b === e)); body(); });
    $("#cNames").onclick = () => show({view: "names"}); $("#cIng").onclick = () => document.querySelector('nav [data-tab="ingr"]').click();
  }
  function card(){
    const d = C.data, root = box("cards"), x = d.dishes.find(y => y.dish === C.key || y.names.includes(C.key)) || {dish: C.key, names: [C.key], menu: {}, card: null}, I = id => d.items.find(i => i.id == id) || {name: "?", unit: "pcs"};
    const row = (g = {}) => { const i = g.item_id ? I(g.item_id) : null, b = i && i.unit !== "pcs" && g.qty >= 1000; return `<div class="crow"><select class="in ci" aria-label="${t("s_ing")}"><option value="">—</option>${d.items.map(k => opt(k.id, k.name, k.id === g.item_id)).join("")}</select><input class="in cq" inputmode="decimal" autocomplete="off" aria-label="${t("h_qty")}" value="${i ? String(+(b ? g.qty / 1000 : g.qty).toFixed(3)).replace(".", ",") : ""}"><select class="in cu" aria-label="${t("i_unit")}">${i ? units(i.unit, b ? UN[i.unit][0] : UN[i.unit].at(-1)) : ""}</select></div>`; };
    const ing = x.card ? x.card.ing : [];
    root.innerHTML = `<div class="fhead"><div><h1>${esc(x.dish)}</h1><p class="sub">${t("c_norm")}</p></div><button class="pill" id="cBack">${C.from === "stock" ? t("s_back") : t("c_back")}</button></div>
      <div class="cgrid"><div class="fbox"><h2 style="margin-bottom:12px">${t("c_comp")}</h2><div id="cRows">${Array.from({length: Math.max(12, ing.length + 2)}, (_, n) => row(ing[n])).join("")}</div><div class="pills" style="margin:12px 0 8px"><button class="pill dark" id="cSave">${t("c_save")}</button><button class="pill" id="cMore">${t("c_more")}</button></div><p class="sub">${t("c_hint")}</p></div>
      <div><div class="fbox"><h2>${t("c_now")}</h2>${x.card ? `${x.card.at ? `<p class="sub">${t("c_ch")} ${dt(x.card.at)}</p>` : ""}${ing.map(g => `<div class="ln"><span>${esc(I(g.item_id).name)}</span><b>${q(g.qty, I(g.item_id).unit)}</b></div>`).join("")}` : `<p class="sub">${t("c_nowno")}</p>`}</div>
      <div class="fbox"><h2>${t("c_menu")}</h2>${Object.entries(x.menu).map(([p, m]) => `<div class="ln"><span>${esc(p)}<br><small>${esc(m.name)}</small></span><b>${m.price ? fmt(m.price) + " ₸" : "—"}</b></div>`).join("") || `<p class="sub">${t("c_menuno")}</p>`}</div></div></div>`;
    const bind = r => { r.querySelector(".ci").onchange = e => { S.dirty = true; const i = e.target.value ? I(e.target.value) : null; r.querySelector(".cu").innerHTML = i ? units(i.unit, UN[i.unit].at(-1)) : ""; if (!i) r.querySelector(".cq").value = ""; }; r.querySelector(".cq").oninput = r.querySelector(".cu").onchange = () => { S.dirty = true; }; };
    root.querySelectorAll(".crow").forEach(bind);
    $("#cMore").onclick = () => { for (let n = 0; n < 4; n++) { $("#cRows").insertAdjacentHTML("beforeend", row()); bind($("#cRows").lastElementChild); } };
    const leave = () => { if (!free()) return; S.dirty = false; if (C.from === "stock") { C.from = ""; C.view = "list"; document.querySelector('nav [data-tab="stock"]').click(); } else show({view: "list"}); };
    $("#cBack").onclick = leave;
    $("#cSave").onclick = e => act(e.target, async () => {
      const lines = [...root.querySelectorAll(".crow")].map(r => ({id: r.querySelector(".ci").value, qty: val(r.querySelector(".cq")), unit: r.querySelector(".cu").value}));
      if (lines.some(l => !l.id && l.qty)) throw new Error(t("s_ing") + ": —"); const use = lines.filter(l => l.id);
      if (!use.length && !(x.card && confirm(t("c_delq")))) return;
      await bApi("/api/cards", "PUT", {dish: x.dish, lines: use}); S.dirty = false; S.data = null; await cards(); toast(t("c_saved")); });
  }
  function names(){
    const d = C.data, root = box("cards"), all = d.dishes.map(x => x.dish).sort((a, b) => a.localeCompare(b, "ru")), sel = (id, l) => `<label class="f" style="flex:1 1 220px">${l}<select class="in" id="${id}"><option value="">—</option>${all.map(n => opt(n, n)).join("")}</select></label>`;
    root.innerHTML = `<div class="fhead"><div><h1>${t("c_names")}</h1><p class="sub">${t("n_sub")}</p></div><button class="pill" id="cBack">${t("c_back")}</button></div>
      <div class="fbox"><h2>${t("n_sim")}</h2>${d.similar.map(s => `<div class="ln" style="align-items:center;flex-wrap:wrap"><span>${esc(s.a)} · ${esc(s.b)}</span><button class="pill" data-a="${esc(s.a)}" data-b="${esc(s.b)}">${t("n_go")}</button></div>`).join("") || `<p class="sub">${t("n_simno")}</p>`}</div>
      <div class="fbox" id="nForm"><h2 style="margin-bottom:12px">${t("n_h")}</h2><div class="pills" style="margin:0;align-items:flex-end">${sel("nA", t("n_a"))}${sel("nB", t("n_b"))}<label class="f" style="flex:1 1 220px">${t("n_m")}<select class="in" id="nM"></select></label><button class="pill dark" id="nGo">${t("n_go")}</button></div></div>
      <div class="fbox"><h2>${t("n_done")}</h2>${d.glued.length ? `<div class="tw"><table><thead><tr><th>${t("n_m")}</th><th>${t("n_var")}</th></tr></thead><tbody>${d.glued.map(g => `<tr><td>${esc(g.dish)}</td><td>${g.variants.map(v => `${esc(v.name)} <button class="lnk dim" data-un="${esc(v.key)}" data-n="${esc(v.name)}">${t("n_un")}</button>`).join("<br>")}</td></tr>`).join("")}</tbody></table></div>` : `<p class="sub">${t("n_none")}</p>`}</div>`;
    const m = () => { $("#nM").innerHTML = [$("#nA").value, $("#nB").value].filter(Boolean).map(n => opt(n, n)).join(""); }; $("#nA").onchange = $("#nB").onchange = m;
    on(root, "[data-a]", "click", e => { $("#nA").value = e.dataset.a; $("#nB").value = e.dataset.b; m(); $("#nForm").scrollIntoView({behavior: "smooth", block: "center"}); $("#nM").focus({preventScroll: true}); });
    $("#cBack").onclick = () => show({view: "list"});
    const done = async msg => { S.data = null; await cards(); toast(msg); };
    $("#nGo").onclick = e => act(e.target, async () => { await bApi("/api/cards/glue", "POST", {a: $("#nA").value, b: $("#nB").value, main: $("#nM").value}); await done(t("n_ok")); });
    on(root, "[data-un]", "click", e => { if (confirm(T("n_unq", {n: e.dataset.n}))) act(e, async () => { await bApi("/api/cards/unglue", "POST", {alias: e.dataset.un}); await done(t("n_un") + ": " + e.dataset.n); }); });
  }

  // ---------- переключение вкладок ----------
  const TABS = {stock, cards, ingr}, run = id => TABS[id]();
  window.lightTab = id => { if (!(id in TABS)) return;
    if (id === "stock" && !S.jump) S.view = "all"; if (id === "cards" && !C.jump) { C.view = "list"; C.from = ""; } if (id === "ingr") G.view = ""; S.jump = C.jump = false; run(id); };
  // уход с несохранёнными числами
  document.querySelector("nav").addEventListener("click", e => { const b = e.target.closest("button"); if (b && S.dirty) { if (!confirm(t("s_leave"))) { e.stopPropagation(); e.preventDefault(); } else S.dirty = false; } }, true);
  window.addEventListener("beforeunload", e => { if (S.dirty) e.preventDefault(); });
  document.querySelectorAll('[data-i18n="tab_cards"],[data-i18n="tab_ingr"]').forEach(e => e.textContent = t(e.dataset.i18n));
  const cur = document.querySelector("nav button.on[data-tab]")?.dataset.tab; if (cur in TABS) lightTab(cur);
})();
