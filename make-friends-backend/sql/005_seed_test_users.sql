-- ============================================================
-- MakeFriends 测试账号资料补齐（005）
-- 说明：账号本体通过 /api/auth/register 注册（密码由你在注册时自行设置，BCrypt 由后端生成），
--       本文件只补齐城市/职业/爱好/签名等资料字段。
-- ============================================================

SET NAMES utf8mb4;
USE make_friends;

UPDATE `users` SET city='武汉', occupation='UI设计师', hobbies='摄影,旅行,咖啡', signature='用设计让生活更好看一点', birthday='1999-05-18', age=27, email='alice@example.com' WHERE phone='13800000001';
UPDATE `users` SET city='北京', occupation='软件工程师', hobbies='编程,游戏,篮球', signature='代码写累了就来一盘排位', birthday='1998-03-02', age=28, email='bob@example.com' WHERE phone='13800000002';
UPDATE `users` SET city='上海', occupation='设计师', hobbies='绘画,展览,烘焙', signature='周末不是在美术馆就是在厨房', birthday='2000-11-09', age=26, email='cici@example.com' WHERE phone='13800000003';
UPDATE `users` SET city='上海', occupation='金融分析师', hobbies='投资理财,跑步,阅读', signature='理性看市场，热情过生活', birthday='1997-07-21', age=29, email='david@example.com' WHERE phone='13800000004';
UPDATE `users` SET city='广州', occupation='大学生', hobbies='追剧,美食,旅行', signature='大学四年，想把广州吃个遍', birthday='2003-09-14', age=23, email='emma@example.com' WHERE phone='13800000005';
UPDATE `users` SET city='深圳', occupation='系统管理员', hobbies='无人机,露营,健身', signature='服务器不出事，周末就去山里', birthday='1996-01-30', age=30, email='frank@example.com' WHERE phone='13800000006';
UPDATE `users` SET city='杭州', occupation='教师', hobbies='阅读,茶道,园艺', signature='教书育人，也养花养草', birthday='1995-04-12', age=31, email='grace@example.com' WHERE phone='13800000007';
UPDATE `users` SET city='成都', occupation='产品经理', hobbies='火锅,旅行,摄影', signature='做产品的人，也想把生活做成作品', birthday='1999-12-05', age=27, email='henry@example.com' WHERE phone='13800000008';
UPDATE `users` SET city='南京', occupation='心理咨询师', hobbies='冥想,阅读,养猫', signature='愿意听你说话，也愿意陪你走一段', birthday='1998-06-08', age=28, email='iris@example.com' WHERE phone='13800000009';
UPDATE `users` SET city='西安', occupation='律师', hobbies='徒步,历史,吉他', signature='法治与山海，都想走一走', birthday='1997-10-19', age=29, email='jack@example.com' WHERE phone='13800000010';
