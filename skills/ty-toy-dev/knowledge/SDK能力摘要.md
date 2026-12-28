# Toy SDK 能力摘要

本文件是开发辅助摘要，覆盖 2026-12-19 维护基线的 43 项公开方法。官方 Markdown 自报更新于 2026-12-18。完整参数、DTO 与细节到官方页面查看或下载，本文不附带官方原文。

## 官方来源

- SDK 能力文档 https://www.bilibili.com/toy/publish/sdk
- 本次公告 https://www.bilibili.com/opus/1282361334969663494
- 官方日志列表 https://www.bilibili.com/tribee/home/86?category_id=799

## 使用与验证

先处理 SDK 未载入，再按方法探测能力并捕获实际错误。登录、资料确认、业务 status、媒体权限与作者后台配置分别判断。调用时核对官方更新，同一批次复用证据，离线摘要不承诺即时更新。

本地校验仅覆盖随包摘要。要校验官方下载原件，使用完整归档模式并提供与下载文件对应的来源清单。接口适用性仍须在目标 App/Web、预览与实际 Toy 分别验收。

## 方法

<a id="api-issupport"></a>
### isSupport · 能力探测

`isSupport(ability: string): Promise<boolean>`

ability 为能力名字符串，也可查询 navigate.<type> 或 getUserProfile.level。

登录要求为不要求。探测结果仅代表当前层声明的能力，getRankInfo 的旧宿主页仍可能拒绝。

失败与降级处理遵循以下建议。能力缺失时关闭对应入口或提供该功能的本地体验。

<a id="api-navigate"></a>
### navigate · 站内与商业跳转

`navigate(req: NavigateReq): Promise<void>`

type、id 必填，extra 可选。16 类站内目标、shop/creative/item 商业目标及 collection/suit 收藏集与装扮目标。

登录要求为未统一声明。详见跳转类型表。新增类型逐项探测，商业跳转不得传非空 extra，归因参数由平台生成。 collection/suit 逐项探测；id 为 1～20 位数字字符串。collection 可传 lottery_id，extra 只透传非空字符串，平台容器参数不能覆盖。App 取决于宿主页能力，Web 新开标签页。

失败与降级处理遵循以下建议。unsupported 时提示升级或跳转相关空间。失败时留在当前页面，保留进度。

<a id="api-saveimagetoalbum"></a>
### saveImageToAlbum · 保存图片

`saveImageToAlbum(req: SaveImageReq): Promise<SaveImageResp>`

url 与 base64Data 至少提供一个，同时提供时优先 url。hintMsg 可选。

登录要求为未统一声明。base64 字符串最多 5242880 字符，含前缀和空白。建议控制在约 2M 内，大图使用 url。

失败与降级处理遵循以下建议。Web 使用用户点击触发的浏览器图片下载。App 拒绝权限时显示保存失败并允许稍后重试。

<a id="api-savemediatoalbum"></a>
### saveMediaToAlbum · 保存图片或视频

`saveMediaToAlbum(req: SaveMediaReq): Promise<SaveMediaResp>`

type 为 image 或 video。url、base64Data、blob 至少一项，优先级按此顺序。mimeType、fileName、hintMsg、metadata 可选。

登录要求为未统一声明。url 单文件最多 200MB。base64 图片 5MB、视频 20MB，按字符串长度。文件名不含路径且最多 64 字符。180 秒未完成视为 timeout。

失败与降级处理遵循以下建议。旧客户端 image 可由 SDK 转用 saveImageToAlbum，video 不支持。Web 使用浏览器下载，iOS webm 等不支持时更换兼容格式。

<a id="api-share"></a>
### share · 分享 Toy 链接

`share(req: ShareReq): Promise<void>`

path 必填，使用当前 Toy 根目录内的相对路径，可附 query。

登录要求为未统一声明。绝对 URL 和 ../ 越界会拒绝。页面不在 /toy/<slug>/ 下不支持。

失败与降级处理遵循以下建议。Web 展示当前 Toy 链接供用户主动分享，不生成任意外站跳转入口。

<a id="api-getqrcode"></a>
### getQrCode · 生成当前 Toy 二维码

`getQrCode(req?: QrCodeReq): Promise<QrCodeResp>`

req 可省略，path 可省略或为空，默认 index.html。size 为 80 到 1024 的整数，默认 320。

登录要求为未统一声明。只能指向本 Toy 页面，不能编码任意文本或外部地址。

失败与降级处理遵循以下建议。缺少正式 Toy 上下文时不假造正式链接，隐藏二维码并提示在正式 Toy 内打开。

<a id="api-sharepicture"></a>
### sharePicture · 分享图片本身

`sharePicture(req: SharePictureReq): Promise<void>`

url 与 base64Data 至少一项，优先 url。

登录要求为未统一声明。base64 最大 2M，由客户端校验。仅 App 支持。

失败与降级处理遵循以下建议。Web 提供浏览器保存图片，保留原图供用户自行分享。

<a id="api-closebrowser"></a>
### closeBrowser · 关闭 Toy 容器

`closeBrowser(): Promise<void>`

不接受参数。

登录要求为未统一声明。仅 B站 App 的 WebView 容器可用。

失败与降级处理遵循以下建议。Web 保留普通页面，不假定脚本能关闭用户原有标签页。

<a id="api-getuserprofile"></a>
### getUserProfile · 用户资料与 Toy 内标识

`getUserProfile(): Promise<UserProfileResp>`

不接受参数。

登录要求为要求登录。不会提供 UID/MID。toyOpenId 仅在当前 Toy 内关联，不能作身份凭证，也不能放入埋点或公开日志。

失败与降级处理遵循以下建议。拒绝或未登录时保留游客体验。level 缺失表示无法判断，不能记成 LV0。不要反复弹确认。

<a id="api-getidentitytoken"></a>
### getIdentityToken · 后端验证身份令牌

`getIdentityToken(): Promise<IdentityTokenResp>`

不接受参数。

登录要求为要求登录。Toy 需开通外部服务访问能力。后端检查签名、alg、iss、aud、exp，可按 jti 去重。有效期内复用令牌。

失败与降级处理遵循以下建议。未开通或不支持时禁用需要可信身份的服务端操作。拒绝授权时保留其他玩法，不凭 toyOpenId 放行。

<a id="api-gettribeemembership"></a>
### getTribeeMembership · 小站站友状态

`getTribeeMembership(req: TribeeMembershipReq): Promise<TribeeMembershipResp>`

tribeeId 必须是正整数 number。字符串数字非法。

登录要求为未登录返回 anonymous。每 Toy 每个北京时间自然日最多查询 20 个不同小站。同站重复查询不额外计站数。只能查询当前用户。

失败与降级处理遵循以下建议。anonymous 引导登录，not_member 可由点击跳小站。小站不可用时展示公开内容。请求失败显示重试，不推定为非站友。页面结果仅用于体验分流，不能单凭它发权益。

<a id="api-getauthorprofile"></a>
### getAuthorProfile · 当前作者公开资料

`getAuthorProfile(): Promise<AuthorProfileResp>`

不接受参数，不能指定作者。

登录要求为不要求登录。认证 role/type 的数字枚举含义未定义，不自行解释。

失败与降级处理遵循以下建议。失败时展示静态作者说明或隐藏统计，不用缺省数值冒充真实粉丝数。

<a id="api-getauthorvideos"></a>
### getAuthorVideos · 按引用批量查作者视频

`getAuthorVideos(req: AuthorVideosReq): Promise<AuthorVideosResp>`

videos 为 1 到 50 项，每项 aid 与 bvid 只能选一个。

登录要求为不要求登录。只返回当前作者投稿或参与联合创作且对用户可见的视频。去重并保留首次请求顺序。

失败与降级处理遵循以下建议。删除、不可见或作者不匹配时逐项隐藏。数据请求失败时提供重试，避免空白页面。

<a id="api-getauthorvideorange"></a>
### getAuthorVideoRange · 按时间取作者视频

`getAuthorVideoRange(req?: AuthorVideoRangeReq): Promise<AuthorVideoRange>`

req 可省略。start/end 为 unix 秒的闭区间，默认 end 为当前时间、start 为 end 前 365 天。

登录要求为不要求登录。跨度最多 366 天，每页最多 50 条，按时间升序。分页固定 end，用末项 publishTime 续 start，并按 bvid 去重。

失败与降级处理遵循以下建议。空数组显示暂无视频。hasMore 但没有新增 bvid 或时间不前进时停止自动翻页并提示，避免无限循环。需完整字段再用 getAuthorVideos。

<a id="api-getauthorrelation"></a>
### getAuthorRelation · 当前用户与作者的关系

`getAuthorRelation(): Promise<AuthorRelationResp>`

不接受参数，作者固定为当前 Toy 作者。

登录要求为要求登录，业务状态 unauthorized 表示未登录。外部手机浏览器业务状态 unsupported，并引导打开 App。isCharging 不提供具体充电档位。

失败与降级处理遵循以下建议。未登录引导登录，未关注保留未完成状态。请求失败显示未知，不把失败当成已关注或未关注。

<a id="api-getvideouseractions"></a>
### getVideoUserActions · 视频点赞投币收藏状态

`getVideoUserActions(req: VideoUserActionsReq): Promise<VideoUserActionsResp>`

aids 与 videos 恰好选一项。每批 1 到 50 个，aid 为正整数，videos 中 aid/bvid 二选一。

登录要求为要求登录，业务状态 unauthorized 表示未登录。限当前作者投稿或联合投稿。aid/bvid 指向同片会合并。外部手机浏览器 unsupported 且 items 为空。

失败与降级处理遵循以下建议。partial 时只更新成功项。未完成任务与失败查询分开显示，返回 Toy 后由用户手动检查。

<a id="api-getannualreport"></a>
### getAnnualReport · 粉丝年度回忆

`getAnnualReport(req: AnnualReportReq): Promise<AnnualReport>`

edition 必须为四位年份字符串，例如 2026 应传字符串。

登录要求为要求登录。目前仅年度挚爱关系有相应数据。官方预计 2026 年 12 月下旬上线，之前为调试示例。2027-03-31 下线。

失败与降级处理遵循以下建议。预览和外部手机浏览器不支持。未满 14 周岁且已实名时不给数据。无年报、下线、请求失败分开处理，http_error 不能直接推定无年报。

<a id="api-getchargeunlock"></a>
### getChargeUnlock · 包月充电档位检查

`getChargeUnlock(req: ChargeUnlockReq): Promise<ChargeUnlockResp>`

minPrice 必填，单位为分的正整数，600 对应 6 元，平台上限为 1 万元。

登录要求为要求登录，业务状态 unauthorized 表示未登录。所有 Toy 可接入，无需白名单。预览不可用。其他不支持的容器模式见类型注释。

失败与降级处理遵循以下建议。非 ok 保持锁定并区分未登录、未授权、暂不可用。不要把查询失败解释为已付费或确定未付费。

<a id="api-openchargepanel"></a>
### openChargePanel · 打开包月充电收银台

`openChargePanel(req: OpenChargePanelReq): Promise<void>`

minPrice 为分的正整数，与 getChargeUnlock 保持一致。

登录要求为沿用平台充电流程，文档未单列未登录错误。所有 Toy 可接入，无需白名单。预览不支持。

失败与降级处理遵循以下建议。取消或返回后保留进度，交由 onChargeUnlockChange 更新鉴权结果。支付窗口打开失败时提供原按钮重试。

<a id="api-onchargeunlockchange"></a>
### onChargeUnlockChange · 充电状态变化订阅

`onChargeUnlockChange(listener: (result: ChargeUnlockResp) => void): () => void`

listener 接收 ChargeUnlockResp。先成功执行一次 getChargeUnlock 建立门槛与基线。

登录要求为继承最近 getChargeUnlock 的登录条件。上游失败不触发回调。多个档位不能假定此监听同时分别追踪，SDK 只说明最近一次 minPrice。

失败与降级处理遵循以下建议。回调原地修改界面，不整页刷新，不叠加可见性轮询或重复查询。卸载时取消订阅。

<a id="api-setcloudstorage"></a>
### setCloudStorage · 批量写玩家云存档

`setCloudStorage(items: Record<string, string>): Promise<void>`

items 必须为普通 Record<string,string> 对象，按同名 key 覆盖。

登录要求为要求登录。按登录用户与 Toy 隔离，最多 128 个键。key 最多 128 字节且只含字母数字下划线短横线，禁止 __ 前缀。value 最多 1024 字节。

失败与降级处理遵循以下建议。合并提交并在结算等节点保存，失败保留待保存状态，不能显示云端已保存。

<a id="api-getcloudstorage"></a>
### getCloudStorage · 读玩家云存档

`getCloudStorage(keys?: string[]): Promise<Record<string, string>>`

keys 可省略，省略或空数组读取全部。键规则同 setCloudStorage。

登录要求为要求登录。不自动解析 JSON。跟随登录态跨设备，按用户与 Toy 隔离。

失败与降级处理遵循以下建议。空对象为没有存档，和请求失败分开处理。解析失败时回到可恢复默认值并保留诊断。

<a id="api-removecloudstorage"></a>
### removeCloudStorage · 删玩家云存档键

`removeCloudStorage(keys: string[]): Promise<void>`

keys 为要删除的键数组，遵循云存档键规则。

登录要求为要求登录。不能删除 __ 开头的平台保留键。受配额限制。

失败与降级处理遵循以下建议。删除失败保留界面现状并提示重试，清档入口由产品决定是否二次确认。

<a id="api-setsharedstorage"></a>
### setSharedStorage · 写跨 Toy 共享存档

`setSharedStorage(storageId: string, items: Record<string, string>): Promise<void>`

storageId 与 items 必填。storageId 为 st_ 加 16 位小写字母数字。items 规则同云存储。

登录要求为要求登录。按玩家与存档隔离，被授权作者名下各 Toy 共用数据。存档需在创作中心创建。

失败与降级处理遵循以下建议。no_permission 与 not_found 属配置问题，停止无效重试。失败时保留本地进度并说明未同步。

<a id="api-getsharedstorage"></a>
### getSharedStorage · 读跨 Toy 共享存档

`getSharedStorage(storageId: string, keys?: string[]): Promise<Record<string, string>>`

storageId 必填，keys 可省略或空数组以读取全部。

登录要求为要求登录。私有云存档不会自动迁移。共享存档 key/value 约束与云存储一致，总键数额度未单独写明。

失败与降级处理遵循以下建议。找不到存档或作者无权时提示配置错误。空存档走新用户流程，请求失败走可恢复提示。

<a id="api-removesharedstorage"></a>
### removeSharedStorage · 删当前玩家共享存档键

`removeSharedStorage(storageId: string, keys: string[]): Promise<void>`

storageId 与 keys 必填。

登录要求为要求登录。仅影响当前玩家自己的值。作者在创作中心删除整个存档才影响所有玩家。

失败与降级处理遵循以下建议。权限或存档不存在错误不循环重试，失败时保留未删除状态。

<a id="api-submitscore"></a>
### submitScore · 提交挑战成绩

`submitScore(req: SubmitScoreReq): Promise<SubmitScoreResp>`

score 必填，board 可省略默认 1，支持 1 到 5。

登录要求为要求登录。提交绝对分数，整数范围 -16777216 到 16777215。只保留较高分，同分提交幂等但仍耗配额。

失败与降级处理遵循以下建议。每次结算提交一次，按钮防重入。拒绝或失败保留本地成绩，不能伪造服务端已上榜状态。

<a id="api-getranklist"></a>
### getRankList · 读榜单

`getRankList(req?: RankListReq): Promise<RankItem[]>`

board 默认 1，period 默认 all，可选 month/week/day，limit 可省略。

登录要求为游客可读。前 limit 名，后端默认上限不超过 100。分数降序，同分先取得者优先，名次不并列。

失败与降级处理遵循以下建议。空数组显示暂无成绩。失败保留旧数据并标出更新时间，刷新由玩家主动触发。

<a id="api-getrankinfo"></a>
### getRankInfo · 读榜单和参与人数

`getRankInfo(req?: RankListReq): Promise<RankInfoResp>`

参数与 getRankList 相同。

登录要求为游客可读。游客、已清除和作者处置的成绩不计人数。周期按北京时间切换，总榜累计。isSupport 为 true 仍可能不支持。

失败与降级处理遵循以下建议。仅遇 unsupported 时改用 getRankList，同时隐藏人数或标记暂不可用，不能用 list.length 冒充总人数。

<a id="api-getmyrank"></a>
### getMyRank · 读我的排名

`getMyRank(req?: MyRankReq): Promise<MyRankResp>`

board 默认 1，period 默认 all。

登录要求为要求登录。判断是否上榜必须用 ranked，0 分与负分都可能上榜。

失败与降级处理遵循以下建议。未登录显示登录后查看，空榜显示未上榜。查询失败显示未知，保留本地挑战结果。

<a id="api-clearscore"></a>
### clearScore · 清除本人的榜单成绩

`clearScore(req?: ClearScoreReq): Promise<void>`

boards 可省略或为空，默认榜位 1，支持 1 到 5，重复去重，任一非法整次拒绝。

登录要求为要求登录。选中榜位的总月周日榜一起清除，只能清自己，之后可重新提交。

失败与降级处理遵循以下建议。入口说明清除范围，成功后再刷新榜单与本人状态。失败不能假定已删除，也不应自动重传旧成绩。

<a id="api-requestcamera"></a>
### requestCamera · 申请摄像头流

`requestCamera(options?: MediaRelayOptions): Promise<MediaStream>`

options 仅接受 facingMode，user 为默认前置，environment 为后置，不能附加其他字段。

登录要求为按登录用户、Toy、设备记录业务授权，未登录具体错误未单列。业务拒绝、系统拒绝、无设备或占用等均可失败。支持环境仍需硬件和系统允许。

失败与降级处理遵循以下建议。按 error.name 显示权限或设备问题，不反复请求。退出采集时 stopMedia，保留不使用摄像头的玩法。

<a id="api-requestmicrophone"></a>
### requestMicrophone · 申请麦克风流

`requestMicrophone(): Promise<MediaStream>`

不接受任何参数。

登录要求为业务授权记录同摄像头，未登录具体错误未单列。SDK 不直接返回录音文件、音量或本地路径。

失败与降级处理遵循以下建议。拒绝或设备错误时显示可恢复提示。退出时单独 stopMedia 麦克风流。

<a id="api-stopmedia"></a>
### stopMedia · 释放媒体采集

`stopMedia(stream: MediaStream): Promise<void>`

stream 使用 requestCamera 或 requestMicrophone 返回的原始 MediaStream 对象。

登录要求为跟随已创建会话。摄像头与麦克风的流分别释放。仅停止 UI 播放不足以证明设备释放。

失败与降级处理遵循以下建议。清理逻辑保证执行，并在真机核验轨道终止和设备指示灯熄灭。

<a id="api-oncontainerchange"></a>
### onContainerChange · 监听容器布局

`onContainerChange(listener: ContainerStateListener): () => void`

listener 接收完整 ToyContainerState。

登录要求为不要求登录。仅 App。状态含设备、尺寸、方向、沉浸与安全区，尺寸与安全区为 CSS px。

失败与降级处理遵循以下建议。Web 使用普通响应式布局。注册前探测，注册本身也捕获同步异常，卸载时取消。

<a id="api-getcontainerstate"></a>
### getContainerState · 读取容器状态

`getContainerState(): Promise<ToyContainerState>`

不接受参数。

登录要求为不要求登录。仅 App，读取一次不能替代后续布局监听。

失败与降级处理遵循以下建议。Web 或失败时使用普通布局，并在真实 App 再验安全区。

<a id="api-setcontainermode"></a>
### setContainerMode · 请求方向与沉浸模式

`setContainerMode(req: SetContainerModeReq): Promise<void>`

orientation 可取 portrait、landscape、auto，immersive 为布尔值，至少填一项。

登录要求为不要求登录。同时改变方向和沉浸时一次提交。手机不支持横屏与非沉浸组合，旧客户端可能无状态通知。

失败与降级处理遵循以下建议。先订阅再请求，无匹配状态保持待确认，不显示切换成功。失败时保持可用布局。

<a id="api-onplayerchange"></a>
### onPlayerChange · 监听宿主视频播放器

`onPlayerChange(listener: PlayerStateListener): () => void`

listener 接收 ToyPlayerState。

登录要求为不要求登录。position/duration/timestamp 为毫秒，rate 在暂停、卡顿、未就绪时为 0。实时位置由采样值插值，changedFields 不含 timestamp。

失败与降级处理遵循以下建议。仅 App。不靠回调频率驱动进度条，Web 隐藏宿主播放器控制。

<a id="api-getplayerstate"></a>
### getPlayerState · 读宿主播放器状态

`getPlayerState(): Promise<ToyPlayerState>`

不接受参数。

登录要求为不要求登录。仅 App，单位与 onPlayerChange 一致。

失败与降级处理遵循以下建议。无宿主播放器或请求失败时关闭相关控制，不阻塞游戏入口。

<a id="api-setplayerstate"></a>
### setPlayerState · 控制宿主播放器

`setPlayerState(req: SetPlayerStateReq): Promise<void>`

position 为非负整数毫秒，playing/muted 为布尔值，至少填一项。

登录要求为不要求登录。未传项保持不变，超时长位置交客户端处理。多项更新一次发出以避免中间状态。

失败与降级处理遵循以下建议。仅 App，调用失败保留当前 UI，以状态读取或监听更新真实状态。

<a id="api-onpageclose"></a>
### onPageClose · 监听页面关闭

`onPageClose(listener: PageCloseListener): () => void`

listener 为无参数回调。

登录要求为不要求登录。仅 App，不等待回执，关闭后注册不会补发。

失败与降级处理遵循以下建议。关键存档在结算或数据产生时持久化，关闭回调仅做尽力清理。

<a id="api-checkinputsafety"></a>
### checkInputSafety · 检测玩家公开输入

`checkInputSafety(req: CheckInputSafetyReq): Promise<CheckInputSafetyResp>`

text 非空且最多 16384 个 UTF-8 字节，scene 可选，最多 64 字节且仅 ASCII 字母数字及 _.:-。

登录要求为要求登录。不返回命中词、位置、规则或供应商。多个输入合为一次，限流 reject 307044 与 unavailable 返回分开。

失败与降级处理遵循以下建议。rejected 要求修改内容，unavailable 或请求失败暂不公开内容，提示重试。不能把检测豁免理解为内容可跳过检查。

<a id="api-llmchat"></a>
### llmChat · 作者托管 AI 对话

`llmChat(req: LlmChatReq): Promise<LlmChatResp>`

messages 1～50 条，合计最多 20000 字符，至少一条 user；role 为 system/user/assistant，content 非空。maxTokens 为整数 1～2048，默认 2048；temperature 为 0～2。

登录要求为要求登录，未登录 llmCode 为 not_login。先 isSupport('llmChat')；Toy 不获取作者 Key、厂商或模型信息。全部输入过平台审核，输出不经平台审核。作者配置每玩家每分钟及每 Toy 每天次数，日额度北京时间次日 0 点恢复。

失败与降级处理遵循以下建议。按 error.llmCode 处理，缺少配置隐藏或禁用入口，未登录提示平台登录，配额不足停止自动重试，错误信息按官方 error.message 展示。处理截断和未知错误。

## 公告与平台能力

### 设备方向与运动传感器

类别为 `browser_api`。运行容器与预览页已放行浏览器设备方向和运动事件。按浏览器检查事件、设备、权限、手势及实际数据，不能编造 toy 陀螺仪方法，也不能据公告认定所有设备均可用。

### 审核申诉与二次复核

类别为 `publishing_workflow`。在发布平台处理 AI 二次复核与人工申诉，游戏内 SDK 无对应方法，申诉结果由平台决定。

### 发布后台作者手工补分

类别为 `publishing_workflow`。作者在发布平台补录分数，不是使用当前玩家 SDK 修改其他玩家成绩。

### 站内与站外页面跳转规则

类别为 `platform_policy`。所有已发布与未发布 Toy 禁止站外页面、外部 iframe 和直接 bilibili://。站内使用 navigate，获批精确 host 网络请求另行判断。

### 新版详情页与容器安全区

类别为 `platform_policy`。2026-12-14 起新上传或更新作品走新详情页，App 使用 SDK 的 CSS px 安全区并监听变化。

## 资料差异

- subscription-return。按各方法具体声明调用并在卸载时取消，不将它们统一当 Promise。
- board-range。手册按当前 Markdown 的 1~5 记录，默认示例使用 board 1，4/5 需真实宿主验证。
- annual-errors。兼容这些错误类型，未知或 http_error 走临时不可用，不能推定无年报。
- charge-refresh。已有 onChargeUnlockChange 时由 SDK 重查，不再叠加自己监听 visibilitychange 请求。
- sourcemap。区分允许识别的后缀与产物打包要求，生产 sourcemap 设为 false。
