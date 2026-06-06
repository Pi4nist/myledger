-- 系统预设分类数据
-- 支出分类
INSERT INTO categories (name, type, icon, color, is_preset, user_id, sort_order) VALUES
('餐饮美食', 'expense', '🍽️', '#EF4444', TRUE, NULL, 1),
('交通出行', 'expense', '🚗', '#F97316', TRUE, NULL, 2),
('购物消费', 'expense', '🛒', '#EAB308', TRUE, NULL, 3),
('住房物业', 'expense', '🏠', '#22C55E', TRUE, NULL, 4),
('医疗健康', 'expense', '💊', '#06B6D4', TRUE, NULL, 5),
('教育学习', 'expense', '📚', '#3B82F6', TRUE, NULL, 6),
('休闲娱乐', 'expense', '🎮', '#8B5CF6', TRUE, NULL, 7),
('通讯网络', 'expense', '📱', '#EC4899', TRUE, NULL, 8),
('人情往来', 'expense', '🎁', '#F43F5E', TRUE, NULL, 9),
('其他支出', 'expense', '📌', '#6B7280', TRUE, NULL, 10);

-- 收入分类
INSERT INTO categories (name, type, icon, color, is_preset, user_id, sort_order) VALUES
('工资薪酬', 'income', '💰', '#10B981', TRUE, NULL, 1),
('奖金分红', 'income', '🎉', '#14B8A6', TRUE, NULL, 2),
('投资收益', 'income', '📈', '#6366F1', TRUE, NULL, 3),
('兼职副业', 'income', '💼', '#8B5CF6', TRUE, NULL, 4),
('退款报销', 'income', '💳', '#06B6D4', TRUE, NULL, 5),
('其他收入', 'income', '📌', '#6B7280', TRUE, NULL, 6);
