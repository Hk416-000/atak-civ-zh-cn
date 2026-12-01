# ATAK-CIV 简体中文（zh-rCN）术语规范表

本术语表用于统一 `TAK-Product-Center/atak-civ`（5.5.1.10）简体中文汉化，面向中国大陆测绘、应急救援、户外及态势感知使用习惯，兼顾专业性与界面简洁度。

## 一、核心原则

1. **国际通用缩写与标准代号保留英文**，不强行生硬直译：
   - 坐标与测绘：`MGRS`、`UTM`、`DD`、`DM`、`DMS`、`WGS84`、`DTED`、`SRTM`、`DEM`、`KML`、`KMZ`、`GPX`、`GeoTIFF`、`GeoPDF`、`MBTiles`、`WMS`、`WMTS`、`WFS`、`GRG`
   - 高度与基准：`HAE`（椭球高）、`MSL`（海拔高/平均海平面）、`AGL`（离地高）
   - 协议与系统：`ATAK`、`TAK`、`TAK Server`、`CoT`、`BFT`、`ADS-B`、`AIS`、`GPS`、`GNSS`、`NMEA`、`SA`（态势感知）、`BLE`、`BT`、`UDP`、`TCP`、`SSL`、`TLS`、`RTSP`、`RTMP`、`SRT`、`HLS`、`VPN`、`LDAP`、`OAuth`、`QR`、`NFC`、`SIP`、`XMPP`、`VoIP`
   - 战术标准缩写（在 9-Line / CAS / CFF / SEAD 等专业界面中保留或“中文（缩写）”）：`9-Line`、`CAS`、`CFF`、`SEAD`、`MEDEVAC`、`CASEVAC`、`HLZ`、`LZ`、`DZ`、`IP`、`BP`、`OP`、`TRP`、`SPI`、`ROE`、`PID`、`BDA`、`EO/IR`、`FLIR`、`UAS`、`UAV`、`UGV`、`RF`、`EW`、`CBRN`、`IED`、`UXO`、`NBC`
2. **大陆简体用词规范**（禁止直接照搬 `values-zh-rTW` 的港台用词）：
   - `圖示 / 圖示集` → **图标 / 图标集**
   - `重新命名` → **重命名**
   - `偏好設定` → **偏好设置** 或 **设置**
   - `伺服器` → **服务器**
   - `網路` → **网络**
   - `檔案 / 資料夾` → **文件 / 文件夹**
   - `匯入 / 匯出` → **导入 / 导出**
   - `訊息` → **消息**
   - `預設` → **默认**
   - `視窗 / 對話方塊` → **窗口 / 对话框**
   - `裝置` → **设备**
   - `螢幕` → **屏幕**
   - `記憶體 / 儲存空間` → **内存 / 存储空间**
   - `藍牙` → **蓝牙**
   - `選單` → **菜单**
   - `按鈕` → **按钮**
   - `載入` → **加载**
   - `啟用 / 停用` → **启用 / 禁用**
   - `取消 / 確定` → **取消 / 确定**（`OK` 译作 **确定**，而非“好”）
   - `移除 / 刪除` → **移除 / 删除**
   - `資訊` → **信息**
   - `程式 / 應用程式` → **程序 / 应用**
   - `外掛 / 外掛程式` → **插件**
   - `影片 / 視訊` → **视频**
   - `音訊` → **音频**
   - `座標` → **坐标**
   - `海拔高度剖面圖` → **高程剖面图**

## 二、ATAK 核心功能与测绘术语对照

| 英文原词 | 简体中文标准译法 | 说明 |
| --- | --- | --- |
| Callsign | 呼号 | 人员/设备呼号 |
| Team / Squad | 小队 / 编组 | 团队颜色编组 |
| Role | 角色 / 职务 | 如组长、成员、医护等 |
| Waypoint | 航点 | 路线上的关键节点 |
| Checkpoint | 检查点 | 路线检查点 |
| Route | 路线 | 导航/规划路线 |
| Breadcrumb / Breadcrumbs | 轨迹点 / 航迹 | 移动留下的历史轨迹 |
| Track / Track History | 轨迹 / 轨迹历史 | 运动轨迹记录 |
| Marker / Map Item | 标记 / 地图要素 | 地图上的点位或图元 |
| Point Dropper | 标点工具 | 快速投点工具 |
| Red X / Grid / Point | 红叉标记 / 网格 / 点位 | |
| Bearing | 方位角 | |
| Range | 距离 | Range & Bearing → 距离与方位（测距测向） |
| Range & Bearing (R&B) | 测距测向（R&B） / 距离与方位 | |
| Heading | 航向 | |
| Course | 航迹角 / 航向 | |
| Azimuth | 方位角 | |
| Elevation | 高程 / 仰角 | 地形语境用“高程”，天线/视线角度用“仰角” |
| Altitude | 高度 / 海拔高度 | |
| Slant Range | 斜距 | |
| Clamped (to ground) | 贴地 | |
| True North / Magnetic North / Grid North | 真北 / 磁北 / 坐标北 | |
| Mils | 密位 | 角度单位 |
| Degrees | 度 | |
| Geofence | 地理围栏 | |
| Bloodhound | 追踪导引（Bloodhound） / 追踪导引 | 目标动态追踪工具 |
| Bullseye | 靶心参照点（Bullseye） / 靶心 | 战术参考点 |
| Range Rings | 距离环 | |
| Overlay / Overlay Manager | 图层 / 图层管理器 | |
| Imagery / Map Source | 影像 / 地图源 | |
| Tile / Map Tiles | 瓦片 / 地图瓦片 | |
| Mission Package / Data Package | 任务包 / 数据包 | |
| Data Sync | 数据同步 | |
| GeoChat | 地理聊天 / GeoChat | ATAK 聊天模块 |
| Contacts | 联系人 | |
| Alerts | 告警 | |
| Emergency / Alert Beacon | 紧急求救 / 紧急信标 | |
| Sensor / Sensor FOV | 传感器 / 传感器视场（FOV） | |
| Viewshed | 视域分析 | 通视/可视区域分析 |
| Line of Sight (LOS) | 通视 / 视线（LOS） | |
| Elevation Profile | 高程剖面图 | |
| Contour Lines | 等高线 | |
| Contour Interval | 等高距 | 等高线间隔 |
| Major Lines / Minor Lines | 计曲线 / 首曲线 | 等高线测绘标准术语 |
| Resection | 后方交会 | 测绘定位方法 |
| Heat Map | 热力图 | |
| Drawing / Shape | 绘图 / 图形 | |
| Polygon / Polyline | 多边形 / 折线 | |
| Rectangle / Circle | 矩形 / 圆形 | |
| Lasso | 套索 | 框选/套索选择工具 |
| Radial Menu | 环形菜单 | 点击地图要素弹出的环形操作菜单 |
| Action Bar / Toolbar | 操作栏 / 工具栏 | |
| Drop-down | 侧边面板 / 下拉面板 | ATAK 中 DropDown 指侧滑/展开面板 |
| Import Manager | 导入管理器 | |
| Export | 导出 | |
| Quick Pic | 快拍 | 快速拍照并带地理标签 |
| Video Player / Video Alias | 视频播放器 / 视频流别名 | |
| Stale | 过期 / 失效 | CoT 要素超时状态 |
| Friendly / Hostile / Neutral / Unknown | 友方 / 敌方 / 中立 / 未知 | 态势识别属性 |
| Affiliation | 敌我属性 / 归属 | |
| Remarks | 备注 | |
| Attachments | 附件 | |
| JumpMaster | 跳伞指挥（JumpMaster） | 空降跳伞辅助工具 |
| Fire / Fires | 火力支援 | |
| Airspace | 空域 | |
| 3D Model | 三维模型 / 3D 模型 | |
| Rubber Sheet | 图像配准（Rubber Sheet） | 地图图像拉伸配准 |
| Compass | 指南针 / 罗盘 | |
| Scale Bar | 比例尺 | |
| Lock / Unlock | 锁定 / 解锁 | |
| Self Marker / Self Location | 自身标记 / 本机位置 | |
| Mesh Network | 自组网 / Mesh 网络 | |
| TAK Server | TAK 服务器 | |
| Certificate / Enrollment | 证书 / 注册 | |
| Plugin | 插件 | |
| Preference / Preferences | 设置 / 偏好设置 | |

## 三、Android XML 格式铁律（校验脚本强制检查）

1. **格式化占位符必须 100% 严格一致**：`%s`、`%d`、`%f`、`%1$s`、`%2$d`、`%.2f`、`%%` 等的数量、索引、类型转换符必须与英文原文完全一致，不可删改或错位。
2. **换行与转义保留**：原字符串中的 `\n`、`\t`、`\'`、`\"`、HTML 实体（如 `&lt;`、`&gt;`、`&amp;`）必须保持有效语义与合法转义。
3. **首尾空白引号保留**：若英文原值使用双引号包裹以保留首尾空格（如 `" of "`、`"Remove "`），译文按需处理并在写回 XML 时由脚本统一保证 Android 资源合法性。
4. **简短适配移动端 UI**：按钮、标签、菜单项尽量精炼（2～6 字为佳），避免在手机小屏或环形菜单上截断换行。
5. **绝对不漏译**：除非原文是纯品牌名、纯符号、纯单位/缩写（如 `MGRS`、`UTM`）、上游机读持久化键值（见 `scripts/validate_chunk.py` 中 `PROTECTED_MACHINE_VALUE_KEYS`），或暂缺确切业务释义的状态代号（如 `Land Slide`、`Bosco` 经审阅确认保留原文），否则均应准确译为简体中文。
