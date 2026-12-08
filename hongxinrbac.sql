/*
 Navicat MySQL Data Transfer

 Source Server         : 127.0.0.1
 Source Server Type    : MySQL
 Source Server Version : 80406
 Source Host           : 127.0.0.1:3306
 Source Schema         : hongxinrbac

 Target Server Type    : MySQL
 Target Server Version : 80406
 File Encoding         : 65001

 Date: 22/10/2026 15:53:51
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for access
-- ----------------------------
DROP TABLE IF EXISTS `access`;
CREATE TABLE `access`  (
  `id` int(0) NOT NULL AUTO_INCREMENT,
  `module_name` varchar(255) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT '0',
  `type` tinyint(1) NULL DEFAULT NULL,
  `action_name` varchar(255) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT NULL,
  `url` varchar(255) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT NULL,
  `module_id` int(0) NULL DEFAULT NULL,
  `sort` int(0) NULL DEFAULT NULL,
  `description` varchar(255) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT NULL,
  `add_time` int(0) NULL DEFAULT NULL,
  `status` int(0) NULL DEFAULT NULL,
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 117 CHARACTER SET = utf8mb3 COLLATE = utf8mb3_general_ci ROW_FORMAT = Compact;

-- ----------------------------
-- Records of access
-- ----------------------------
INSERT INTO `access` VALUES (52, '管理员管理', 1, '', '', 0, 100, '管理员管理', 0, 1);
INSERT INTO `access` VALUES (53, '角色管理', 1, '', '', 0, 100, '角色管理', 0, 1);
INSERT INTO `access` VALUES (54, '管理员管理', 2, '管理员列表', 'manager', 52, 100, '管理员列表', 0, 1);
INSERT INTO `access` VALUES (55, '管理员管理', 2, '增加管理员', 'manager/add', 52, 100, '管理员列表', 0, 1);
INSERT INTO `access` VALUES (56, '管理员管理', 3, '编辑管理员', 'manager/edit', 52, 100, '编辑管理员', 0, 1);
INSERT INTO `access` VALUES (57, '管理员管理', 3, '删除管理员', 'manager/delete', 52, 100, '删除管理员', 0, 1);
INSERT INTO `access` VALUES (59, '角色管理', 2, '角色列表', 'role', 53, 100, '角色列表', 0, 1);
INSERT INTO `access` VALUES (60, '角色管理', 2, '增加角色', 'role/add', 53, 100, '增加角色', 0, 1);
INSERT INTO `access` VALUES (61, '角色管理', 3, '编辑角色', 'role/edit', 53, 100, '编辑角色', 0, 1);
INSERT INTO `access` VALUES (62, '角色管理', 3, '删除角色', 'role/delete', 53, 100, '删除角色', 0, 1);
INSERT INTO `access` VALUES (63, '权限管理', 1, '', '', 0, 100, '权限管理', 0, 1);
INSERT INTO `access` VALUES (64, '权限管理', 2, '权限列表', 'access', 63, 100, '', 0, 1);
INSERT INTO `access` VALUES (67, '权限管理', 2, '增加权限', 'access/add', 63, 100, '', 0, 1);
INSERT INTO `access` VALUES (68, '轮播图管理', 1, '', '', 0, 100, '', 0, 1);
INSERT INTO `access` VALUES (69, '轮播图管理', 2, '轮播图列表', 'focus', 68, 101, '1111', 0, 1);
INSERT INTO `access` VALUES (70, '轮播图管理', 2, '增加轮播图', 'focus/add', 68, 100, '增加轮播图', 0, 1);
INSERT INTO `access` VALUES (71, '轮播图管理', 3, '编辑轮播图', 'focus/edit', 68, 100, '', 0, 1);
INSERT INTO `access` VALUES (75, '轮播图管理', 3, '删除轮播图', 'focus/delete', 68, 100, '', 0, 1);
INSERT INTO `access` VALUES (76, '管理员管理', 3, '执行增加管理员', 'manager/doAdd', 52, 100, '执行增加', 0, 1);
INSERT INTO `access` VALUES (77, '管理员管理', 3, '执行修改管理员', 'manager/doEdit', 52, 100, '执行修改', 0, 1);
INSERT INTO `access` VALUES (78, '角色管理', 3, '执行增加角色', 'role/doAdd', 53, 100, '执行增加', 0, 1);
INSERT INTO `access` VALUES (79, '角色管理', 3, '执行修改角色', 'role/doEdit', 53, 100, '执行修改', 0, 1);
INSERT INTO `access` VALUES (80, '角色管理', 3, '角色授权', 'role/auth', 53, 100, '', 0, 1);
INSERT INTO `access` VALUES (81, '角色管理', 3, '执行角色授权', 'role/doAuth', 53, 100, '执行授权', 0, 1);
INSERT INTO `access` VALUES (82, '权限管理', 3, '修改权限', 'access/edit', 63, 100, '执行修改', 0, 1);
INSERT INTO `access` VALUES (83, '权限管理', 3, '删除权限', 'access/delete', 63, 100, '', 0, 1);
INSERT INTO `access` VALUES (84, '权限管理', 3, '执行增加权限', 'access/doAdd', 63, 100, '', 0, 1);
INSERT INTO `access` VALUES (85, '权限管理', 3, '执行修改权限', 'access/doEdit', 63, 100, '执行修改', 0, 1);
INSERT INTO `access` VALUES (86, '轮播图管理', 3, '执行增加', 'focus/doAdd', 68, 100, '', 0, 1);
INSERT INTO `access` VALUES (87, '轮播图管理', 3, '执行修改轮播图', 'focus/doEdit', 68, 100, '', 0, 1);
INSERT INTO `access` VALUES (88, '轮播图管理', 3, '执行删除轮播图', 'focus/doDelete', 68, 100, '', 0, 1);
INSERT INTO `access` VALUES (89, '轮播图管理', 3, '上传轮播图图片', 'focus/upload', 68, 100, '', 0, 1);

-- ----------------------------
-- Table structure for focus
-- ----------------------------
DROP TABLE IF EXISTS `focus`;
CREATE TABLE `focus`  (
  `id` int(0) NOT NULL AUTO_INCREMENT,
  `title` varchar(255) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT NULL,
  `focus_type` tinyint(1) NULL DEFAULT NULL,
  `focus_img` varchar(255) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT NULL,
  `link` varchar(255) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT NULL,
  `sort` int(0) NULL DEFAULT NULL,
  `status` tinyint(1) NULL DEFAULT NULL,
  `add_time` int(0) NULL DEFAULT NULL,
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 20 CHARACTER SET = utf8mb3 COLLATE = utf8mb3_general_ci ROW_FORMAT = Compact;

-- ----------------------------
-- Records of focus
-- ----------------------------
INSERT INTO `focus` VALUES (14, '小米手机', 1, 'static/upload/20210915/1631677671.jpg', 'http://www.itying.com', 100, 1, 1631677671);
INSERT INTO `focus` VALUES (15, '2022北京车展招展函下载', 1, '', 'http://www.itying.com', 100, 1, 1631677692);
INSERT INTO `focus` VALUES (16, '小米电视', 2, 'static/upload/20210915/1631679244.jpg', 'http://www.itying.com', 100, 1, 1631679244);

-- ----------------------------
-- Table structure for manager
-- ----------------------------
DROP TABLE IF EXISTS `manager`;
CREATE TABLE `manager`  (
  `id` int(0) NOT NULL AUTO_INCREMENT,
  `username` varchar(255) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT NULL,
  `password` varchar(255) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT NULL,
  `mobile` varchar(11) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT NULL,
  `email` varchar(255) CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NULL DEFAULT NULL,
  `status` tinyint(1) NULL DEFAULT NULL,
  `role_id` int(0) NULL DEFAULT NULL,
  `add_time` int(0) NULL DEFAULT NULL,
  `is_super` tinyint(1) NULL DEFAULT 0,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `role_id`(`role_id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 29 CHARACTER SET = utf8mb3 COLLATE = utf8mb3_general_ci ROW_FORMAT = Compact;

-- ----------------------------
-- Records of manager
-- ----------------------------
INSERT INTO `manager` VALUES (1, 'admin', 'e10adc3949ba59abbe56e057f20f883e', '152016111', '5188611114@qq.com', 1, 9, 1771238408, 1);
INSERT INTO `manager` VALUES (2, 'zhangsan', 'e10adc3949ba59abbe56e057f20f883e', '1520111122', '342338691122@qq.com', 1, 14, 1771338208, 0);
INSERT INTO `manager` VALUES (6, 'lisi', 'e10adc3949ba59abbe56e057f20f883e', '1520171111', '11114292@qq.com', 1, 16, 1771433401, 0);
INSERT INTO `manager` VALUES (10, 'wagnwu', 'e10adc3949ba59abbe56e057f20f883e', '15201686411', '5540241192@qq.com', 1, 9, 1771738408, 0);

-- ----------------------------
-- Table structure for role
-- ----------------------------
DROP TABLE IF EXISTS `role`;
CREATE TABLE `role`  (
  `id` int(0) NOT NULL AUTO_INCREMENT,
  `title` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL,
  `description` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci NULL DEFAULT NULL,
  `status` tinyint(1) NULL DEFAULT NULL,
  `add_time` int(0) NULL DEFAULT NULL,
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 33 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci ROW_FORMAT = Compact;

-- ----------------------------
-- Records of role
-- ----------------------------
INSERT INTO `role` VALUES (9, '超级管理员', '我是一个超级管理员', 1, 1631072961);
INSERT INTO `role` VALUES (14, '软件部门', '软件部门', 1, 1631075350);
INSERT INTO `role` VALUES (16, '销售部门1', '销售部门', 1, 1631589828);

-- ----------------------------
-- Table structure for role_access
-- ----------------------------
DROP TABLE IF EXISTS `role_access`;
CREATE TABLE `role_access`  (
  `id` int(0) NOT NULL AUTO_INCREMENT,
  `role_id` int(0) NOT NULL,
  `access_id` int(0) NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `role_id`(`role_id`) USING BTREE,
  INDEX `access_id`(`access_id`) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 660 CHARACTER SET = utf8mb3 COLLATE = utf8mb3_general_ci ROW_FORMAT = Compact;

-- ----------------------------
-- Records of role_access
-- ----------------------------
INSERT INTO `role_access` VALUES (16, 9, 52);
INSERT INTO `role_access` VALUES (17, 9, 54);
INSERT INTO `role_access` VALUES (18, 9, 55);
INSERT INTO `role_access` VALUES (19, 9, 53);
INSERT INTO `role_access` VALUES (20, 9, 59);
INSERT INTO `role_access` VALUES (21, 9, 60);
INSERT INTO `role_access` VALUES (22, 9, 61);
INSERT INTO `role_access` VALUES (23, 9, 62);
INSERT INTO `role_access` VALUES (24, 9, 63);
INSERT INTO `role_access` VALUES (25, 9, 64);
INSERT INTO `role_access` VALUES (26, 9, 67);
INSERT INTO `role_access` VALUES (27, 9, 82);
INSERT INTO `role_access` VALUES (28, 9, 83);
INSERT INTO `role_access` VALUES (29, 9, 84);
INSERT INTO `role_access` VALUES (30, 9, 85);
INSERT INTO `role_access` VALUES (31, 9, 70);
INSERT INTO `role_access` VALUES (32, 9, 71);
INSERT INTO `role_access` VALUES (53, 14, 52);
INSERT INTO `role_access` VALUES (54, 14, 54);
INSERT INTO `role_access` VALUES (55, 14, 55);
INSERT INTO `role_access` VALUES (56, 14, 56);
INSERT INTO `role_access` VALUES (57, 14, 57);
INSERT INTO `role_access` VALUES (58, 14, 76);
INSERT INTO `role_access` VALUES (59, 14, 53);
INSERT INTO `role_access` VALUES (60, 14, 59);
INSERT INTO `role_access` VALUES (61, 14, 60);
INSERT INTO `role_access` VALUES (62, 14, 61);
INSERT INTO `role_access` VALUES (63, 14, 62);
INSERT INTO `role_access` VALUES (64, 14, 78);
INSERT INTO `role_access` VALUES (65, 14, 79);
INSERT INTO `role_access` VALUES (66, 14, 80);
INSERT INTO `role_access` VALUES (67, 14, 81);
INSERT INTO `role_access` VALUES (639, 16, 64);
INSERT INTO `role_access` VALUES (640, 16, 67);
INSERT INTO `role_access` VALUES (641, 16, 78);
INSERT INTO `role_access` VALUES (642, 16, 79);
INSERT INTO `role_access` VALUES (643, 16, 80);
INSERT INTO `role_access` VALUES (644, 16, 81);
INSERT INTO `role_access` VALUES (645, 16, 82);
INSERT INTO `role_access` VALUES (646, 16, 83);
INSERT INTO `role_access` VALUES (647, 16, 84);
INSERT INTO `role_access` VALUES (648, 16, 53);
INSERT INTO `role_access` VALUES (649, 16, 85);
INSERT INTO `role_access` VALUES (650, 16, 59);
INSERT INTO `role_access` VALUES (651, 16, 60);
INSERT INTO `role_access` VALUES (652, 16, 61);
INSERT INTO `role_access` VALUES (653, 16, 62);
INSERT INTO `role_access` VALUES (654, 16, 63);

-- ----------------------------
-- Table structure for user
-- ----------------------------
DROP TABLE IF EXISTS `user`;
CREATE TABLE `user`  (
  `id` int(0) NOT NULL AUTO_INCREMENT,
  PRIMARY KEY (`id`) USING BTREE
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_general_ci ROW_FORMAT = Compact;

-- ----------------------------
-- Records of user
-- ----------------------------

SET FOREIGN_KEY_CHECKS = 1;
