# 家庭中餐菜谱 SOP

给家中烹饪帮手看的图文菜谱：**简单英文＋中文菜名、先配料再步骤、完整照片或拼图配简短说明**。每页步骤数灵活，放不下就加页，不能为了页数省略任何必要动作。家庭为 3 位成人和 1 位儿童，食量约合 3.5 成人份，3.5 不是人数。
每周一到周六固定菜单，用户指定每天做什么；文件按星期整理，菜谱文件夹用英文餐次前缀分组。

## 厨房英语

[家庭厨房英语词表 · A4 打印版](docs/家庭厨房英语词表.pdf) 第 1–18 页用现有菜谱学词汇和菜名。第 19–28 页拓展常见调料、食材、用具、烹调方法和口感，第 29–30 页练习厨房与餐桌对话。打印后可遮住右栏自测。电子版可点页脚跳转，点带下划线的音标查词典。

词表以学习英语为目的，可收录家庭尚未使用的食材、用具和做法。家庭库存与单菜用料仍以各自的记录为准。修改 `docs/kitchen-english.txt` 后运行 `python3 scripts/build_glossary.py` 单独生成词表。

## 查看样稿与菜单

- [周一午餐：红烧排骨 A4 样稿](recipes/01-monday/01-lunch-red-braised-pork-ribs/周一-中饭-红烧排骨.pdf)
- [周一晚餐：红烧黄鱼（甜椒丝版，详细清鱼步骤）](recipes/01-monday/02-dinner-red-braised-yellow-croaker/周一-晚饭-红烧黄鱼.pdf)
- [周一晚餐：荷兰豆炒木耳胡萝卜片](recipes/01-monday/02-dinner-snow-peas-wood-ear-carrot/周一-晚饭-荷兰豆炒木耳胡萝卜片.pdf)
- [周二早餐：奶酪煎蛋吐司配百香果酸奶](recipes/02-tuesday/00-breakfast-cheesy-egg-toast/周二-早餐-奶酪煎蛋吐司.pdf)
- [周二午餐：板栗羊肚菌桂圆鸡汤](recipes/02-tuesday/01-lunch-chestnut-morel-longan-chicken-soup/周二-中饭-板栗羊肚菌桂圆鸡汤.pdf)
- [周三午餐：清水卤牛腱子](recipes/03-wednesday/01-lunch-clear-braised-beef-shank/周三-中饭-清水卤牛腱子.pdf)
- [周三午餐：甜豆炒木耳胡萝卜片](recipes/03-wednesday/01-lunch-snap-peas-wood-ear-carrot/周三-中饭-甜豆炒木耳胡萝卜片.pdf)
- [周三午餐：芋头腊鸭煲](recipes/03-wednesday/01-lunch-taro-cured-duck-casserole/周三-中饭-芋头腊鸭煲.pdf)
- [周四：豉汁蒸排骨（南瓜垫底）A4 样稿](recipes/04-thursday/01-lunch-black-bean-ribs-pumpkin/周四-中饭-豉汁蒸排骨.pdf)
- [周四午餐：清炒西洋菜（蒜炒）A4 样稿](recipes/04-thursday/01-lunch-garlic-watercress/周四-中饭-蒜炒西洋菜.pdf)
- [周四午餐：白灼虾（九节虾／斑节虾）A4 样稿](recipes/04-thursday/01-lunch-poached-tiger-prawns/周四-中饭-白灼虾.pdf)
- [周四午餐：醋溜绿豆芽 A4 样稿](recipes/04-thursday/01-lunch-vinegar-bean-sprouts/周四-中饭-醋溜豆芽.pdf)
- [周四午餐：包菜炒粉丝](recipes/04-thursday/01-lunch-cabbage-glass-noodles/周四-中饭-包菜炒粉丝.pdf)
- [周四晚饭：水浸银鲳 A4 样稿](recipes/04-thursday/02-dinner-poached-silver-pomfret/周四-晚饭-水浸银鲳.pdf)
- [周四晚餐：西蓝苔炒褐蘑菇 A4 样稿](recipes/04-thursday/02-dinner-broccolini-brown-mushrooms/周四-晚饭-西蓝苔炒蘑菇.pdf)
- [周四晚饭：醋溜白菜（无辣椒）A4 样稿](recipes/04-thursday/02-dinner-vinegar-napa-cabbage/周四-晚饭-醋溜白菜.pdf)
- [周五中饭：小蘑菇冬笋鸡汤 A4 样稿](recipes/05-friday/01-lunch-mushroom-bamboo-chicken-soup/周五-中饭-小蘑菇冬笋鸡汤.pdf)
- [周五中饭：芦笋炒褐蘑菇 A4 样稿](recipes/05-friday/01-lunch-asparagus-brown-mushrooms/周五-中饭-芦笋炒褐蘑菇.pdf)
- [周五中饭：白灼大鱿鱼 A4 样稿](recipes/05-friday/01-lunch-blanched-large-squid/周五-中饭-白灼大鱿鱼.pdf)
- [周五晚饭：八角煮毛豆 A4 样稿](recipes/05-friday/02-dinner-star-anise-edamame/周五-晚饭-八角煮毛豆.pdf)
- [周五晚饭：豆豉油麦菜 A4 样稿](recipes/05-friday/02-dinner-black-bean-lettuce/周五-晚饭-豆豉油麦菜.pdf)
- [周五晚饭：炒花蛤 A4 样稿](recipes/05-friday/02-dinner-stir-fried-clams/周五-晚饭-炒花蛤.pdf)
- [周六中饭：排骨玉米胡萝卜汤 A4 样稿](recipes/06-saturday/01-lunch-pork-ribs-corn-carrot-soup/周六-中饭-排骨玉米胡萝卜汤.pdf)
- [周六中饭：西红柿炒鸡蛋 A4 样稿](recipes/06-saturday/01-lunch-tomato-scrambled-eggs/周六-中饭-西红柿炒鸡蛋.pdf)
- [周六中饭：芦笋炒褐蘑菇 A4 样稿](recipes/06-saturday/01-lunch-asparagus-brown-mushrooms/周六-中饭-芦笋炒褐蘑菇.pdf)
- [周六中饭：鸭肝肠炒菜心苗 A4 样稿](recipes/06-saturday/01-lunch-duck-liver-sausage-choy-sum/周六-中饭-鸭肝肠炒菜心苗.pdf)
- [周六晚饭：蒜苔炒肉丝 A4 样稿](recipes/06-saturday/02-dinner-garlic-scape-pork/周六-晚饭-蒜苔炒肉丝.pdf)
- [周六晚饭：三鲜汤（煎蛋、虾仁、蘑菇、豆腐、皱皮包菜）A4 样稿](recipes/06-saturday/02-dinner-three-fresh-soup/周六-晚饭-三鲜汤.pdf)
- [待安排：蒜蓉小白菜旧格式 A4 样稿](recipes/00-unassigned/garlic-bok-choy/待安排-餐次未定-蒜蓉小白菜.pdf)
- [待安排：胡萝卜炒肉](recipes/00-unassigned/carrot-pork/待安排-餐次未定-胡萝卜炒肉.pdf)
- [待安排：梅花肉白菜炖粉条](recipes/00-unassigned/pork-napa-cabbage-noodles/待安排-餐次未定-梅花肉白菜炖粉条.pdf)
- [待安排：蘑菇彩椒胡萝卜炒鸡腿肉](recipes/00-unassigned/mushroom-pepper-carrot-chicken/待安排-餐次未定-蘑菇彩椒胡萝卜炒鸡腿肉.pdf)
- [家庭 context](context/kitchen.json)
- [周一到周六固定菜单索引](context/weekly-menu.json)
- [菜谱整理流程与规则](docs/recipe-standard.md)：以后制作菜谱的统一规范；[试做记录模板](docs/trial-log-template.md)

周一午餐安排红烧排骨（排骨750 g）：长柄不锈钢炒锅冷水下锅、中火焯水，撇净浮沫后转入不锈钢盆；黑色内里的粉红色双耳铸铁锅用于炒制和焖烧，焖烧使用开水。2026-12-09 用户照片确认粉锅配套粉盖有同心圈和金色盖钮，焯水锅为长柄炒锅而非直筒汤锅；品牌、容量及涂层材质未确认。上述用锅功能仅为本菜约定。用户确认保留桂皮、本菜使用冰糖。周四原有500 g豉汁蒸排骨和南瓜垫底做法继续保留，两菜的处理方式分别记录。

周四午餐已指定豉汁蒸排骨、蒜炒西洋菜（250 g，不放姜和味极鲜）及白灼虾（250 g 中等九节虾／斑节虾，不放料酒，先清洗，配 3∶1 醋酱油姜糖蘸料）；豉汁蒸排骨使用 500 g 带骨排骨、300 g 去皮去籽南瓜垫底，按最新 `source-steps-v2` 源图完整呈现步骤。末尾保留撒葱花，暂按 3 g 可选收尾，葱花库存尚未确认。家中已确认没有味极鲜；已有生抽仍保留库存。另加入醋溜绿豆芽（250 g，保留焯水、花椒炸香后捞出、最后加白醋与葱绿的顺序）。周五、周六现已有指定菜谱，周二已安排早餐，周三已安排午餐，周一已安排午餐。小白菜仍在“待安排”，暂保留旧格式，不批量重排历史菜谱。菜单每周重复，无需每周复制一套日期目录。

周四晚饭加入水浸银鲳：野生鱼 2–3 条合计约 400 g，关火盖盖焖 5 分钟；最后先淋热油，再淋蒸鱼豉油。另加入西蓝苔炒褐蘑菇：250 g 西蓝苔＋10颗褐蘑菇，保留整颗计数，按参考教程简化成四组操作。另有醋溜白菜（250 g，陈醋，无干辣椒，糖暂定2 g），保留六步两页。

周五中饭的小蘑菇冬笋鸡汤使用店家斩好的半只鸡、一颗冬笋和一整包小口蘑／褐蘑菇。三页 A4 试做稿用五张冬笋实拍图讲解带壳纵剖、取芯、修根、顺长切片和片形检查。薄片复沸后焯 10 分钟，弃水。鸡肉煸炒后炖汤，先盖盖炖 70 分钟，再加笋片和蘑菇，恢复微沸后炖 20 分钟。

## 文件结构

```text
context/
  kitchen.json                  家庭条件、库存、偏好
  weekly-menu.json              周一到周六的固定菜谱清单
recipes/
  00-unassigned/                尚未指定星期的样稿
    garlic-bok-choy/
      recipe.json              配方、备餐、火候、每步用量和计时
      images/                  写实配图与生成记录
      card.html                可保留的 HTML 中间文件
      待安排-餐次未定-蒜蓉小白菜.pdf  旧格式一页 A4
    carrot-pork/               胡萝卜炒肉
    pork-napa-cabbage-noodles/  梅花肉白菜炖粉条
  01-monday/                   周一
    01-lunch-red-braised-pork-ribs/  中饭：红烧排骨，750 g
  02-tuesday/                  周二
  03-wednesday/                周三
  04-thursday/                 周四
    01-lunch-black-bean-ribs-pumpkin/    豉汁蒸排骨，南瓜垫底
      recipe.json
      notes.md                 完整前提、来源证据与试做说明
      images/                  保留全部源图、步骤图与参考图
      card.html                可保留的 HTML 中间文件
      周四-中饭-豉汁蒸排骨.pdf    完整菜谱，页数按实际排版
    01-lunch-garlic-watercress/       中饭：蒜炒西洋菜
    01-lunch-poached-tiger-prawns/    中饭：白灼虾
    01-lunch-vinegar-bean-sprouts/    中饭：醋溜豆芽
    01-lunch-cabbage-glass-noodles/   中饭：包菜炒粉丝
    02-dinner-broccolini-brown-mushrooms/  晚饭：西蓝苔炒蘑菇
    02-dinner-poached-silver-pomfret/      晚饭：水浸银鲳
    02-dinner-vinegar-napa-cabbage/        晚饭：醋溜白菜
  05-friday/                   周五
  06-saturday/                 周六
templates/                     公用 A4 排版与菜谱结构
scripts/                       检查、排版、PDF 导出
```

每天可以放多道菜，每道菜都是独立目录和一份完整 PDF；页数取实际排版计划，不从固定格数推导。可先按每页 2–4 张完整图规划，但不是硬上限，完整图片和可读性优先。当天菜谱的顺序由 `weekly-menu.json` 中的 `recipes` 数组决定。
最终只交付 PDF，不输出或归档整页 PNG 预览；HTML 可保留为中间文件，`images/` 中的源图、步骤图和参考 PNG 继续保留。
PDF 文件名统一为 **星期-餐次-菜名简写.pdf**，如 `周四-中饭-白灼虾.pdf`、`周四-晚饭-西蓝苔炒蘑菇.pdf`。命名规则保存在家庭 context 的 `confirmed.delivery.pdf_naming`，各菜简名保存在 `short_name_zh`，脚本导出时自动使用；未安排的菜写“待安排”，未知餐次写“餐次未定”。
午餐或晚餐由用户指定后才写入可选字段 `meal`；没有指定时保留为当天菜单，不猜测餐次。目前不设周日菜单。
文件夹统一使用英文餐次前缀：早餐 `00-breakfast-<id>`、中饭 `01-lunch-<id>`、晚饭 `02-dinner-<id>`，方便排序和区分；未指定餐次保留原 `<id>`。`recipe.id` 不含前缀。目录规则写在 context 的 `confirmed.menu_schedule.recipe_directory_naming`；PDF 仍使用中文文件名。

用户指定或更改星期、餐次后，把整道菜放到对应目录，更新 `weekday` / `meal`、图片/试做记录路径、菜单索引和所有下载链接。仅移动文件夹时保留 PDF 内容；菜谱展示内容变更时再重新生成。卡片顶部会显示星期；尚未安排的样稿显示 `DAY NOT ASSIGNED`。
同菜出现在不同星期时，各星期保留完整菜目录，允许独立份量与版本；修改不会自动同步到另一星期。新版菜谱每页右上角印有单菜版本和页码，方便核对散页。[菜谱版本与页眉](docs/recipe-standard.md#菜谱版本与页眉)

## 以后直接这样提出需求

提供星期、菜名、主料量、想改的地方和步骤截图即可；家庭份量、调料库存和已确认偏好从 context 读取，无需每次重复。

> 按项目菜谱整理规则，做周＿的「菜名」。主料用＿g，把＿换成＿，保留＿做法。下面是配料和全部步骤截图。请先核对完整流程，再做简单英文＋中文菜名的 A4 图文菜谱；完整图片等比例缩放，关键动作、用量和时间用大字，小字只作补充。页数目标：＿（未指定则按内容），不能省步骤。

不是每项都必须填，缺失的关键信息再澄清。星期未指定先放待安排目录；不自行编排其他天菜单。

统一执行[整理流程与规则](docs/recipe-standard.md)：

1. 核对全部最新截图与家庭条件，提取完整配料和动作。
2. 明确用量、称重状态、计时起点及完成状态，区分来源事实与试做参数。
3. 保留对应照片/拼图，简短英文替换原字幕；必要局部改图注明示意。
4. 先配料后步骤，以图＋简单大字为主，等比例缩图并灵活分页。
5. 按星期归档，生成 PDF，视觉检查每一页和全部动作，最终只提供 PDF。
6. 记录用户反馈；区分通用偏好、单菜修改和实际试做结果。

当前周四豉汁蒸排骨的两页版是可参考样稿，不把本菜克数、洗肉方式、时间或两页目标自动套给其他菜。详细图像、字号、分页和验收规则统一放在规范中。
本地脚本负责校验与排版；配方、截图对应和内容取舍仍由助手根据资料和你的要求整理。

## 家庭条件与试做

已确认：盐、糖、生抽、白醋、陈醋、姜、蒜、八角、香叶、桂皮、花椒、干颗粒豆豉、生粉、蚝油；燃气灶；有秤；3 位成人和 1 位儿童，约 3.5 成人份；简单英文＋中文菜名。
未确认：食用油、秤的精度、锅具尺寸及其他锅具的锅盖、量勺、调料品牌与盐度、生粉类型、白醋与陈醋品牌及酸度、忌口过敏和口味偏好。

盐用克、生抽用毫升分别定量；明确不加盐时列 0 g，不安排零量投放步骤。食材注明称重状态，排骨注明含骨重量。固定食材用量和调料品牌，通过家庭试吃修订配方，再作为日常厨房卡。
草稿 `draft` → 实际试做 `trial` → 人工确认 `approved`。程序通过和写实配图均不能替代试做。

周四豉汁蒸排骨用量按用户指定保留 500 g 带骨重量，不因家庭食量为 3.5 成人份而按 3.5/4 自动减量；这是一道共享菜，通常另配米饭与其他菜。
当前小白菜样稿：净菜 400 g、蒜 6 g、油 15 ml、水 20 ml、盐 1.5 g、生抽 0 ml。备餐目标 8 分钟，基础烹饪计时 4 分 45 秒；动作切换、检查和必要微调另计。
样稿尚未实际试做。30 cm 带盖炒锅、5 ml 量勺、能分辨 0.1 g 的秤和食用油仍是待确认的使用条件。

## 生成与检查命令

项目已启用 Codex 任务完成后的自动提交与推送规则，见 `AGENTS.md` 第 14 条。Git 提交信息（标题及正文）统一使用英文。完成本次内容检查（菜谱包括 PDF 逐页检查）后，Codex 自动调用同步脚本。提交只包含传入的本次任务路径，遵守 `.gitignore`，其他任务已暂存或正在编辑的文件保持原状。

```bash
python3 scripts/sync_git.py -m "Update Friday blanched squid recipe" -- recipes/05-friday/01-lunch-blanched-large-squid
```

脚本使用当前分支的 upstream；首次使用 `origin` 同名分支并建立跟踪。普通推送被拒绝或网络失败时保留本地提交；解决原因后运行 `python3 scripts/sync_git.py` 仅重试推送。没有文件改动时不会创建空提交。脚本不代替菜谱检查，不会强推或自动合并远端历史。

同步脚本的隔离测试使用临时本地 Git 仓库，可运行 `python3 -m unittest discover -s tests -v`，不会连接项目远端。

Python 3.10 或更高；首次配置可使用虚拟环境：

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/build_recipe.py recipes/04-thursday/01-lunch-black-bean-ribs-pumpkin/recipe.json --check
.venv/bin/python scripts/build_recipe.py recipes/04-thursday/01-lunch-black-bean-ribs-pumpkin/recipe.json --pdf
.venv/bin/python scripts/build_recipe.py recipes/00-unassigned/garlic-bok-choy/recipe.json --check
.venv/bin/python scripts/build_recipe.py recipes/00-unassigned/garlic-bok-choy/recipe.json --pdf
```

已装依赖时用 `python3` 即可。PDF 导出需要 Chrome/Chromium 与 `pdfinfo`（通常由 `poppler-utils` 提供）。`--pdf` 生成 `card.html` 和按星期、餐次、简短菜名命名的 PDF，不生成整页 PNG，不增加 PNG 开关。
省略 `--pdf` 则只生成同目录 `card.html`，不需要浏览器依赖。

手动打印选 A4、100% 比例，关闭浏览器自动添加的页眉页脚。按实际排版计划检查页数，逐页核对配料在前、动作完整连续、照片或拼图未被挤压裁切、英文清楚可读。必要时可把 PDF 页临时渲染到临时目录用于内部检查，不归档或交付这些图片。

脚本检查结构、原料投放合计、命名部位覆盖、资源路径、含糊用量词、状态要求，以及菜谱星期、目录和固定菜单是否一致。新视觉格式还须完整覆盖备餐与制作步骤；导出 PDF 检查纵向 A4 和预期页数。小白菜暂按其旧格式保留一页产物，不代表新格式允许省步。
PDF 页数与预期不符时不能用旧 PDF 冒充新版本；HTML 可能已更新，需核对实际生成结果和 PDF 的全部页面。
这些检查不能验证全部自然语言语义、图片内容、咸淡、实际熟度或实体打印效果；仍须检查画面并实际试做。
