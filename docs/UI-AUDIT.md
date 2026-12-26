# 错题本界面审计

审计对象为 lane/ui-polish 的 967e432，前端与 40937ba 相同。以路由表为准，共 53 个命名入口和 1 个根重定向，教师页 19 个。首页使用 Camera.vue，另拍选择图片后的预览。设备为 Chromium 390×844 触屏和 1440×900 桌面。通过 e2e 辅助函数注册、注入学生与教师会话，机构展示匿名访问，机构管理使用教师身份。测试班级、题目、报告、作业来自本机 8080。确认题目使用本地画布样卷和识别草稿。

## 样式库存

统计 frontend/src 中 CSS 文件与 Vue style 块，去注释与 important，合并空格。色值按字面量，其他按完整声明值计，间距含 margin、padding、gap 的方向变体。顺序为出现次数、不同值数、最高频样例。

- 颜色 1439 次， 211 种。 `#2459ff` × 193、`#fff` × 174、`#52b7ff` × 85、`rgba(11,22,51,0.06)` × 74、`#0b1633` × 71、`#eef3fb` × 70
- 字号 467 次， 16 种。 `12px` × 150、`13px` × 95、`14px` × 63、`11px` × 39、`15px` × 27、`16px` × 26
  - 全集 0.875rem、10px、11px、12px、13px、14px、15px、16px、17px、18px、20px、22px、24px、26px、28px、48px
- 圆角 372 次， 28 种。 `999px` × 82、`12px` × 53、`16px` × 52、`var(--radius-lg)` × 20、`50%` × 20、`14px` × 20
  - 全集 10px、12px、14px、16px、18px、1px、20px、2px、3px、4px、4px 4px 0 0、50%、6px、7px、8px、999px、99px、inherit、var(--radius-lg)、var(--radius-lg) 0 0 var(--radius-lg)、var(--radius-lg) var(--radius-lg) 0 0、var(--radius-lg,16px)、var(--radius-md)、var(--radius-md) var(--radius-md) 0 0、var(--radius-sm)、var(--radius-sm) 0 0 var(--radius-sm)、var(--radius-xl)、var(--radius-xl) var(--radius-xl) 0 0
- 阴影 142 次， 79 种。 `var(--shadow-glow),var(--shadow-inner),var(--shadow-card)` × 13、`var(--shadow-glow)` × 12、`none` × 8、`0 0 8px rgba(31,91,255,0.5)` × 6、`0 16px 32px rgba(31,91,255,0.16)` × 6、`0 4px 16px rgba(31,91,255,0.3)` × 5
- 间距 1049 次， 166 种。 `8px` × 132、`12px` × 87、`16px` × 76、`10px` × 58、`0` × 50、`4px` × 35

另有 203 处渐变， 59 处背景滤镜， 630 处强制优先级。

## 字符清单

采用任务的两个 Unicode 区间，按码点含注释计，变体选择符不另计。行号相对 frontend/src。

- App.vue（9） 27 🌟、57 🎯、77 🌟、252 🌟、306 🔥、322 🎯、338 🌟、398 🔥、413 🌟

- styles/global.css（13） 4 🎨、11 🌤、17 ✨、23 🔮、28 🌟、34 🎯、40 📏、47 🎭、52 🚀、84 🌌、96 🌟、147 🔮、201 ✨

- styles/mobile-optimization.css（5） 1 📱、16 🌟、20 🌌、98 🔮、152 ✨

- views/AiChat.vue（1） 23 ✕

- views/Analyzing.vue（1） 20 ✓

- views/Camera.vue（3） 13 📚、586 🌟、1020 🔥

- views/Categories.vue（2） 390 🌟、638 🔥

- views/CategoryDetail.vue（18） 126 📝、138 ★、138 ☆、229 📝、241 ★、241 ☆、280 ☆、1325 🌑、1332 🎨、1351 🌟、1367 🎨、1382 🎨、1391 🎨、1410 📝、1415 📦、1460 ✨、1489 🌟、1977 🌑

- views/PaperBuilder.vue（10） 390 📊、990 🌟、1006 📋、1048 📝、1153 🌌、1417 🌟、1436 🎯、1485 🔥、1543 🌑、1595 🌑

- views/Profile.vue（1） 20 ✓

- views/QuestionSelector.vue（9） 540 🌟、618 🎨、691 🖼、713 🎯、818 🎨、857 🏷、918 🚀、969 🎭、1075 🌟

- views/Settings.vue（1） 617 🌟

- views/teacher/TeacherBankPicker.vue（1） 38 ✓

- views/teacher/TeacherQuestions.vue（1） 45 ✓

共 75 处，分布在 14 个文件。注释随旧样式清理，正文改用 SVG 或动作名称。

另计 U+FE0F 三次，分别在 styles/global.css 第 11 行和 views/QuestionSelector.vue 第 691、857 行，合计 78 个码点。用更宽的统计口径清零，渲染时再扫 body.innerText，覆盖所有挂载的子组件。

## 缺陷及处理

高表示阅读、交互或溢出风险，中表示层级或一致性问题。定位相对 frontend/src。对暂未显示的交互态按源码审查。

|编号|页面|定位|现状|修法|严重度|
|---|---|---|---|---|---|
|01|全部|App.vue:24|隐藏横向溢出，使越界看似正常|去掉遮掩，限定实际子项宽度|高|
|02|全部|styles/global.css:29|三层阴影和浮动光叠在内容下|统一为纸面细边线|中|
|03|全部|styles/mobile-optimization.css:20|窄屏又加背景光|删除重复的移动主题|中|
|04|底栏|components/AppTabBar.vue .app-tabbar|半透明叠字、标签仅 11px|不透明底色、12px、保留安全区|高|
|05|教师底栏|TeacherTabBar.vue .van-tabbar-item|单独维护 hover 和半透明背景|学生教师共享一套导航样式|中|
|06|登录|.login-page|桌面输入区横跨大屏，说明与表单缺少阅读边界|限制表单宽度，桌面并排展示题本图和表单|高|
|07|登录|.role i|11px 半透明文字叠渐变|简化角色描述，改深色 12px|高|
|08|登录|.cases-link|链接随字高，触摸时容易点空|给出整行热区|高|
|09|首页|.guide-features|先读三段模型宣传才看到拍摄按钮|把取景和选图放在同一视觉组|中|
|10|首页|.guide-title|标题带彩色书本字符|用错题勾改图形，标题单色|中|
|11|照片预览|.remove-icon|移除图标直接接收点击，没有控件名|使用具名图标按钮|高|
|12|分类|.stats-card|数字先于科目，重复装饰|统计并入目录表头，条目按列对齐|中|
|13|分类|.category-icon|每学科直接使用接口色，视觉权重不一|保留学科简称，统一墨色索引|中|
|14|分类|.failed-card|异常信息、进度、跳转混在一起|失败用独立语义色，保留重试入口|高|
|15|分类详情|.mark-btn|两种题目列表都用星号字体表示收藏|SVG 空心与实心并补无障碍名称|高|
|16|分类详情|.question-meta|时间、难度和三项操作挤同一行|允许元信息分行，操作组不拆字|高|
|17|分类详情|.batch-actions|四个批量按钮和计数争宽度|计数独占一行并预留底部空间|高|
|18|分类详情|.detail-modal-footer|长题和多项操作占满弹窗|弹窗可滚动，按钮自适应列数|高|
|19|学习工具|QuestionStudyTools.vue .tool-btn|三项并排按钮高 32px|等宽分组并使用通用热区|高|
|20|题干|QuestionText.vue .question-rich-text|正文仅 14px，矩阵块与文本层级接近|正文 16px，矩阵本地滚动|中|
|21|解析|.empty-icon|完成用字体对号，标题和导航标题重复|完成图形配结果标题|中|
|22|解析|.section-actions|失败时两个破坏性与恢复入口均用 mini|重试与删除分色并扩大触控|高|
|23|解析|.indeterminate-bar|进度动画与装饰动画争注意力|只保留忙碌反馈，支持减少动态|中|
|24|练习|.q-content|短题和答案紧邻，缺思考空间|题干单独留白，解答用分隔线|中|
|25|组卷|.similar-input|长占位说明在小屏被截断|缩短为知识点示例，输入列允许收缩|高|
|26|组卷|.empty-state|通用搜索插画与组卷无关|空白卷面图形和选题说明|中|
|27|组卷|PaperBuilder.vue:390|动态详情模板另有统计图字符|计数用纯文字|中|
|28|确认题目|.category-tags|学科、学段、难度与修改挤在一排|标签换行，修改单列对齐|高|
|29|确认题目|.question-box|识别框发光，干扰阅读|按原图比例保留坐标，用勾选和线型区分|高|
|30|我的|.week-cell|打卡对号依赖字体|统一 SVG，今天使用边线|中|
|31|我的|.hero|头像、等级和统计垂直堆叠|昵称等级归一组，统计右对齐|中|
|32|设置|.van-cell-group|全局强制覆盖字段底色，分组边界含混|白色分组，组内单分割线|中|
|33|设置|.user-card|编辑只有小图标|独立 44px 可聚焦控件|高|
|34|社区|.kicker|英文眉题和审核说明暴露实现语境|简化到学习活动和同学互动|中|
|35|机构目录|.mark|接口色直接作字底，对比不可控|机构色仅作识别标记|高|
|36|机构详情|.hero|品牌双色渐变上压多级正文|固定可读纸面，保留机构色标|高|
|37|学习报告、错因报告|SectionedReport.vue .block|每一小节都带彩条、圆角和阴影|连续阅读版式，章间留白|中|
|38|答疑|.modal-card-close|叉号是字符，关闭难点|具名 SVG 按钮|高|
|39|教师题库|TeacherBankPicker.vue:38|选中状态用字符对号|与学生录入共用确认图标|中|
|40|教师工作台|TeacherHome.vue .kicker|英文标签占用班级概览首行|以班名和工作台标题建立层级|中|
|41|教师题目|TeacherQuestions.vue:45|选择标记与学生端不同|共用勾选图形|中|
|42|教师发卷|TeacherSend.vue .empty .go|无试题时引导入口为行内文字|空态动作独立一行|高|
|43|全局|App.vue router-view|离线缺少持续可见提示|展示网络状态提示，不接管请求|高|
|44|机构目录|OrgCases.vue:10|相对标志地址请求 3060 的 /uploads/，两个视口各两次 404。实际图片在 8080 的 /api/uploads/ 返回 200|展示层解析相对路径，绝对地址原样保留|高|
|45|答疑|.input-bar|底距硬编码 50px，安全区与底栏各算一次|改为共用底栏高度加一次安全区|高|
|46|教师拍摄|.order button|前后移和移除按键仅 24px|图标居中，扩大按钮热区|高|
|47|打卡广场|.composer p|向学生说明审核约束|给出公开范围和每天一次的发布规则|中|
|48|报告列表|.del|删除跟随文本行高，容易误触相邻标题|删除独立按钮，标题独立热区|高|

## 自动化基线

在原始前端、原始测试上执行 npm ci 和 npx playwright test。43 项中 41 通过，耗时 2.9 分钟。11 项 UI 均通过。工作树名称含 ui/，Chromium 项目正则也匹配 API 文件，同一 API 场景在两个项目各失败一次。

失败位于 e2e/api/02-notebook-study.spec.js:104。PUT 只带订正后的题干、科目和难度。QuestionService.java:196 起将请求的 aiAnswer 和 aiAnalysis 完整写入，缺字段会清空。SavedPaperController.java:141 调用 PaperReadiness.forStudentPaper，空答案被拒绝，保存返回 400。归类为组卷前置数据过期，发生在页面改造前。修正方案是保留创建时的答案与解析，新增订正后内容和答案断言，继续检验同一题的组卷、PDF 和删除。

同一测试账号、同一题目复现，PUT 省略两字段后读取答案为空，组卷 400。仅在 PUT 带回创建时的答案和解析后，组卷 200。无须修改服务端。

## 看图补充

- 1440 下登录表单和练习的显示答案按钮接近屏宽。首页三排说明文字靠左，居中的标题和按钮脱节。确认题目的大图把第三题和保存区推到首屏外。目录条目从左读到最右的数字需要横跨整屏。
- 390 下分类详情有两个错题讲解入口。保留两个动作，按题目快捷操作和学习工具分组。互助筛选末项在局部滚动区截断，改用可换行条目。作业提交栏、教师选题栏和对话输入栏需按各自的底栏组合预留空间。
- 加载、断网、空列表、失败重试不全在同一账号出现。清单区分静态审查和实际截图，不能从正常态截图推断所有异常分支都已触发。

## 双视口逐路由复核

[基线截图目录](ui-shots/before/) 以路由名和宽度命名，Root 为根重定向，另有 Camera 预览态。最小高度基于可见 button、a、role=button，含禁用项。空格用“无”标示，未包含自定义点击 div。溢出为根元素超宽像素，旧版 #app 的裁切另见 01。每列均为手机 / 桌面。字符为所有子组件渲染后实测，未触发的弹层、勾选及收藏分支见静态清单。

|路径|截图名|最小高度 px|超宽 px|字符|
|---|---|---|---|---|
|/|Root|48 / 48|0 / 0|📚 / 📚|
|/login|Login|21.5 / 21.5|0 / 0|无 / 无|
|/homepage|Homepage|48 / 48|0 / 0|📚 / 📚|
|/categories|Categories|34 / 34|0 / 0|无 / 无|
|/category/:id|CategoryDetail|22.5 / 22.5|0 / 0|☆ / ☆|
|/paper-builder|PaperBuilder|43 / 32|0 / 0|无 / 无|
|/settings|Settings|44 / 44|0 / 0|无 / 无|
|/question-selector|QuestionSelector|52 / 52|0 / 0|无 / 无|
|/ai-chat|AiChat|21 / 21|0 / 0|无 / 无|
|/analyzing|Analyzing|44 / 44|0 / 0|✓ / ✓|
|/profile|Profile|34.375 / 40|0 / 0|无 / 无|
|/leaderboard|Leaderboard|无 / 无|0 / 0|无 / 无|
|/learning-report|LearningReport|20.375 / 26|0 / 0|无 / 无|
|/learning-report/:id|LearningReportView|无 / 无|0 / 0|无 / 无|
|/report-list|ReportList|20.375 / 26|0 / 0|无 / 无|
|/mistake-report/:id|MistakeReport|无 / 无|0 / 0|无 / 无|
|/variants|Variants|42 / 42|0 / 0|无 / 无|
|/variant-list|VariantList|42 / 42|0 / 0|无 / 无|
|/practice|Practice|44 / 44|0 / 0|无 / 无|
|/explain/:id|QuestionExplain|42.375 / 48|0 / 0|无 / 无|
|/classroom|Classroom|20.375 / 26|0 / 0|无 / 无|
|/class-notebooks|ClassNotebooks|无 / 无|0 / 0|无 / 无|
|/class-notebooks/:id|ClassNotebookPractice|44 / 44|0 / 0|无 / 无|
|/homework|StudentHomework|无 / 无|0 / 0|无 / 无|
|/homework/:id|StudentHomeworkDetail|44 / 44|0 / 0|无 / 无|
|/parent-reports|ParentReports|无 / 无|0 / 0|无 / 无|
|/parent-reports/:id|ParentReportView|32.375 / 38|0 / 0|无 / 无|
|/plaza|CheckinPlaza|34 / 34|0 / 0|无 / 无|
|/community|Community|69.375 / 75|0 / 0|无 / 无|
|/community/help|HelpBoard|30 / 30|0 / 0|无 / 无|
|/community/help/:id|HelpDetail|32 / 32|0 / 0|无 / 无|
|/community/pk|FriendsPk|32 / 32|0 / 0|无 / 无|
|/community/pk/:id|PkPlay|42 / 42|0 / 0|无 / 无|
|/orgs|OrgCases|无 / 无|0 / 0|无 / 无|
|/orgs/:slug|OrgCaseDetail|无 / 无|0 / 0|无 / 无|
|/teacher|TeacherHome|20.375 / 26|0 / 0|无 / 无|
|/teacher/questions|TeacherQuestions|30 / 30|0 / 0|无 / 无|
|/teacher/capture|TeacherCapture|70.375 / 76|0 / 0|无 / 无|
|/teacher/bank-picker|TeacherBankPicker|20.375 / 26|0 / 0|✓✓✓ / ✓✓✓|
|/teacher/sets/:type/:id|TeacherSetDetail|40 / 40|0 / 0|无 / 无|
|/teacher/assistant|TeacherAssistant|30.375 / 36|0 / 0|无 / 无|
|/teacher/paper|TeacherPaperHub|44 / 44|0 / 0|无 / 无|
|/teacher/send|TeacherSend|30.375 / 36|0 / 0|无 / 无|
|/teacher/mine|TeacherMine|50.5 / 50.5|0 / 0|无 / 无|
|/teacher/org|TeacherOrg|42 / 42|0 / 0|无 / 无|
|/teacher/report|TeacherClassReport|30.375 / 36|0 / 0|无 / 无|
|/teacher/students|TeacherStudents|无 / 无|0 / 0|无 / 无|
|/teacher/students/:id|TeacherStudentDetail|34.375 / 40|0 / 0|无 / 无|
|/teacher/class-notebooks|TeacherClassNotebooks|20.375 / 26|0 / 0|无 / 无|
|/teacher/class-notebooks/:id|TeacherNotebookDetail|无 / 无|0 / 0|无 / 无|
|/teacher/homework|TeacherHomework|30.375 / 36|0 / 0|无 / 无|
|/teacher/homework/:id|TeacherHomeworkDetail|42 / 42|0 / 0|无 / 无|
|/teacher/analytics|TeacherAnalytics|无 / 无|0 / 0|无 / 无|
|/teacher/parent-reports/:id|TeacherParentReport|42.375 / 48|0 / 0|无 / 无|

390px 下，31 个入口有低于 44px 的控件，0 个根元素越界，5 个入口出现目标字符。

1440px 下，21 个入口有低于 40px 的控件，0 个根元素越界，5 个入口出现目标字符。
