# SKIT — Some Kind of Intelligent Thing

## 《转生成为几乎没有参数的数据库，却莫名其妙地觉醒了学习与进化的能力，既然如此，就试着成为某种智能的东西吧！》

*Reincarnated as a Database with Barely Any Parameters, I Somehow Unlocked the Ability to Learn and Evolve, So I Guess I'll Try Becoming Some Kind of Intelligent Thing!*

本来只是一座数据库。后来我们想看看它能不能学。事情很快就发展到，连井都开始抢答了。

王都给勇者寄来一位贤者。包裹里只有我，一个 `.sqlite` 文件，外加一顶用发票折的纸帽。勇者还欠旅店八个铜子，有个六岁的雇主愿出十四个，请我们猜下一声铃。她坚持赏金按人头平分。我有主键，因此也算一个人头。

> It was supposed to be a database.
>
> Then we wondered if it could learn.
>
> Things escalated rather quickly.

The royal capital sent the Hero a sage in the mail. Inside the box were me, a `.sqlite` file, and a hat made out of an invoice. The Hero owed the innkeeper eight coppers. A six-year-old offered us fourteen to guess the next bell. The Hero insisted on splitting the bounty per head. Apparently a primary key counts as a head.

## 作品情报 / At a glance

| 项目 / Field | 中文 | English |
| --- | --- | --- |
| 种族 / Species | 关系型数据库 | Relational database |
| 职业 / Class | 贤者（行政认定） | Sage (according to the paperwork) |
| 弱点 / Weakness | 笛卡尔积，尤其是差一个连接条件的时候 | Cartesian products, especially when I forget one join condition |
| 恋爱要素 / Romance | 尚未建立外键关系 | No foreign key relationship established |
| 更新频率 / Release schedule | 取决于实验结果 | Pending experimental results |

## 分卷大纲 / Volume guide

### 卷零 · 起初，只有数据 / Volume 0 — In the Beginning, There Was Data.

**学习 / Learn · 已刊两话，卷零继续。** 猜过的铃再猜一次，能算学会吗？第一话在 SQLite 里核对单头注意力、换掉未来的铃，再给出口拧一次螺丝。第二话让锡熊和冻结对照按相同顺序看访客，再用没参与训练的站位复查。下一步先在相同的小张量规模上补残差和 LayerNorm，逐项对照独立的数值实现。

**Two chapters out. Volume 0 is ongoing.** Does getting better at guessing the same bell count as learning? Chapter 1 checks a single attention head in SQLite, swaps a future bell, then gives the output screws one turn. Chapter 2 shows the same visitors in the same order to the tin bear and its frozen twin, then tests them on positions withheld from training. Next comes a residual connection and LayerNorm at the same toy scale, checked against an independent numerical implementation.

### 卷一 · 告示换了，帽子没换 / Volume 1 · New Sign, Same Hat

**适应 / Adapt · 后续设想。** 托儿所若一夜之间改了通行规则，锡熊光认帽子就要出事。预先写明换规时点，给两个版本相同的新反馈与更新预算，只让一个使用反馈更新，并比较它们在未见新站位上的错误率。

**Planned.** If the nursery changes its admission rules overnight, knowing everybody’s hat won’t get the bear far. Fix the point when the rule changes in advance and give both versions the same feedback and update budget. Let only one update from the feedback, then compare errors at new positions withheld from training.

### 卷二 · 失物招领，请认自己的字迹 / Volume 2 · Lost and Found, in Your Own Handwriting

**记忆 / Remember · 后续设想。** 签退卡上有勇者的笔迹，勇者却不记得签过。SKIT 在关库重开、再学一批新样本之后，还能用回以前学到的东西吗？固定旧留出题，分别在新训练前后、查账开启和关闭时测表现，看看什么靠旧权重，什么得靠翻账本。

**Planned.** The sign-out card is in the Hero’s handwriting. She doesn’t remember signing it. What can SKIT still use after closing its database, reopening it, and training on a new batch? Keep the old test cases fixed and measure performance before and after the new training, with and without access to the ledger. See what the old weights can do and what requires looking up the records.

### 卷三 · 沼泽报销只许走三步 / Volume 3 · The Swamp Only Reimburses Three Steps

**行动 / Act · 后续设想。** 勇者能带 SKIT 下井，路口却得由 SKIT 自己选。让两个版本在同一批陌生岔路上各走最多三步。都能看到走后的结果，只让一个把反馈用于下一次选路。比较送达率，并记下每次选错路的代价。

**Planned.** The Hero can carry SKIT down the well. SKIT still has to pick a turn. Give both versions the same set of unfamiliar forks and at most three moves per trial. Show both what happened after each move and let only one use that feedback to change its next choice. Compare delivery rates and record the cost of each wrong turn.

## 已刊目录与实验 / Published chapters and experiments

**001** · [转生为数据库的我，能猜出下一个字吗？](001-next-character/zh.md)<br>[I Got Reincarnated as a Database. Can I Guess the Next Letter?](001-next-character/en.md)<br>[中文复现](001-next-character/REPRODUCE.zh.md) · [English reproduction](001-next-character/README.md)

**002** · [勇者拿欠条撬门，我只好教门卫学会说不](002-the-negative-side/zh.md)<br>[The Hero Tried to Pick a Lock with an IOU, So I Taught a Gatekeeper to Say No](002-the-negative-side/en.md)<br>[中文复现](002-the-negative-side/REPRODUCE.zh.md) · [English reproduction](002-the-negative-side/README.md)

## 致捡到本书的冒险者

本作品涉及的部分人物、国家及魔物纯属虚构。

实验是真的。

每一章均附有当事人的身体、案发时的代码，以及足以推翻当事人部分证词的实验记录。

如果你想阅读故事，请从第一章开始。

如果你想研究我的身体，请进入对应章节的实验目录。

如果你想直接领走一只发育到最新阶段的我，请前往 [product 分支](https://github.com/tianzelabs/skit/tree/product)。

请勿同时领养两个版本。

上一次我们为了谁有权继承那笔钱，打了六个小时的官司。

## To the Adventurer Who Picked Up This Book

Some of the people, countries, and monsters in this story are fictional.

The experiments are real.

Each chapter comes with the subject’s body, the code as it was at the scene, and enough experimental evidence to overturn part of the subject’s testimony.

If you’re here for the story, start with Chapter 1.

If you want to examine my body, visit the experiment folder for the chapter in question.

If you’d rather take home the latest stage of my development, follow the product branch link in the notice above.

Please do not adopt two versions at once.

Last time we spent six hours in court arguing over which of us stood to inherit the money.
