/* ============================================================
 * RBAC 权限管理系统 — 通用前端脚本
 * 功能：SVG 图标注入 / 菜单交互 / 表单校验 / Toast / 确认弹窗
 * ============================================================ */

(function (global) {
  'use strict';

  /* ---------------- SVG 图标库（stroke 风格，feather 图标） ---------------- */
  var ICONS = {
    shield: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    dashboard: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="9"/><rect x="14" y="3" width="7" height="5"/><rect x="14" y="12" width="7" height="9"/><rect x="3" y="16" width="7" height="5"/></svg>',
    user: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>',
    role: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><line x1="20" y1="8" x2="20" y2="14"/><line x1="23" y1="11" x2="17" y2="11"/></svg>',
    lock: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>',
    key: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 2l-2 2m-7.61 7.61a5.5 5.5 0 1 1-7.778 7.778 5.5 5.5 0 0 1 7.777-7.777zm0 0L15.5 7.5m0 0l3 3L22 7l-3-3m-3.5 3.5L19 4"/></svg>',
    image: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>',
    menu: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="18" x2="21" y2="18"/></svg>',
    home: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><polyline points="9 22 9 12 15 12 15 22"/></svg>',
    logout: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>',
    plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>',
    edit: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>',
    trash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/><line x1="10" y1="11" x2="10" y2="17"/><line x1="14" y1="11" x2="14" y2="17"/></svg>',
    check: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
    search: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    alert: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    info: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>',
    close: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>',
    arrow: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="9 18 15 12 9 6"/></svg>',
    upload: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>'
  };

  /* ---------------- SVG 图标注入 ---------------- */
  function iconEl(name) {
    var div = document.createElement('span');
    div.className = 'inline-icon';
    div.innerHTML = ICONS[name] || ICONS.info;
    return div;
  }

  function injectIcons() {
    document.querySelectorAll('[data-icon]').forEach(function (el) {
      if (el.getAttribute('data-icon') === '') return;
      var name = el.getAttribute('data-icon');
      var tag = el.tagName.toLowerCase();
      if (tag === 'a' || tag === 'button') {
        // 交互元素（链接/按钮）：把 svg 作为直接子元素插入，
        // 保留元素本身的点击/跳转能力，同时兼容 `X svg` 尺寸选择器
        var wrap = iconEl(name);
        var svg = wrap.firstChild;
        svg.classList.add('inline-icon');
        el.insertBefore(svg, el.firstChild);
        el.removeAttribute('data-icon');
      } else {
        // 纯图标容器（span/div）：原逻辑——用携带原属性的图标元素替换自身
        var tmp = iconEl(name);
        tmp.classList.add('inline-icon');
        // 合并样式类
        Array.prototype.forEach.call(el.attributes, function (attr) {
          if (attr.name === 'data-icon') return;
          if (attr.name === 'class') {
            tmp.className += ' ' + attr.value;
          } else if (attr.name === 'style') {
            tmp.setAttribute('style', attr.value);
          } else {
            tmp.setAttribute(attr.name, attr.value);
          }
        });
        el.replaceWith(tmp);
      }
    });
  }

  /* ---------------- 工具函数 ---------------- */
  function isMobile(m) { return /^1\d{10}$/.test(m); }
  function isEmail(e) { return /^[\w.+-]+@[\w-]+(\.[\w-]+)+$/.test(e); }

  /* ---------------- Toast 轻提示 ---------------- */
  function ensureToastWrap() {
    var wrap = document.querySelector('.toast-wrap');
    if (!wrap) {
      wrap = document.createElement('div');
      wrap.className = 'toast-wrap';
      document.body.appendChild(wrap);
    }
    return wrap;
  }

  function toast(message, type) {
    type = type || 'success';
    var wrap = ensureToastWrap();
    var el = document.createElement('div');
    el.className = 'toast ' + type;
    el.appendChild(iconEl(type === 'success' ? 'check' : type === 'error' ? 'alert' : 'info'));
    var span = document.createElement('span');
    span.textContent = message;
    el.appendChild(span);
    wrap.appendChild(el);
    setTimeout(function () {
      el.classList.add('out');
      setTimeout(function () { el.remove(); }, 300);
    }, 2400);
  }

  /* ---------------- 确认弹窗 ---------------- */
  function confirm(message, options) {
    // 兼容两种调用方式：
    //   confirm(message, options) —— 双参数（message 为提示文本）
    //   confirm(options)          —— 单参数（options 直接携带 message/content）
    if (typeof message === 'object' && message !== null) {
      options = message;
    } else {
      options = options || {};
      options.message = message;
    }
    var mask = document.createElement('div');
    mask.className = 'modal-mask show';
    var iconType = options.icon || 'warning';
    mask.innerHTML =
      '<div class="modal" role="dialog">' +
      '  <div class="modal-header">' +
      '    <span>' + (options.title || '提示') + '</span>' +
      '    <button class="modal-close" type="button">&times;</button>' +
      '  </div>' +
      '  <div class="modal-body">' +
      '    <div class="modal-icon ' + iconType + '">' + (ICONS[iconType] || ICONS.info) + '</div>' +
      '    <div class="text-center" style="line-height:1.7;">' + (options.message || options.content || '确定执行该操作吗？') + '</div>' +
      '  </div>' +
      '  <div class="modal-footer">' +
      '    <button class="btn btn-default" data-act="cancel">取消</button>' +
      '    <button class="btn ' + (options.okClass || 'btn-primary') + '" data-act="ok">' + (options.okText || '确定') + '</button>' +
      '  </div>' +
      '</div>';
    document.body.appendChild(mask);

    function close() {
      mask.classList.remove('show');
      setTimeout(function () { mask.remove(); }, 200);
    }
    mask.querySelector('.modal-close').addEventListener('click', close);
    mask.querySelector('[data-act="cancel"]').addEventListener('click', close);
    mask.addEventListener('click', function (e) { if (e.target === mask) close(); });
    mask.querySelector('[data-act="ok"]').addEventListener('click', function () {
      close();
      if (typeof options.onOk === 'function') options.onOk();
    });
  }

  function alert(message, title) {
    var mask = document.createElement('div');
    mask.className = 'modal-mask show';
    mask.innerHTML =
      '<div class="modal" role="dialog">' +
      '  <div class="modal-header"><span>' + (title || '提示') + '</span>' +
      '    <button class="modal-close" type="button">&times;</button></div>' +
      '  <div class="modal-body">' + message + '</div>' +
      '  <div class="modal-footer">' +
      '    <button class="btn btn-primary" data-act="ok">知道了</button>' +
      '  </div>' +
      '</div>';
    document.body.appendChild(mask);
    function close() {
      mask.classList.remove('show');
      setTimeout(function () { mask.remove(); }, 200);
    }
    mask.querySelector('.modal-close').addEventListener('click', close);
    mask.querySelector('[data-act="ok"]').addEventListener('click', close);
    mask.addEventListener('click', function (e) { if (e.target === mask) close(); });
  }

  /* ---------------- 表单校验 ---------------- */
  function bindClearError(form) {
    form.querySelectorAll('.form-control').forEach(function (input) {
      input.addEventListener('input', function () {
        var item = input.closest('.form-item');
        if (item) item.classList.remove('has-error');
      });
      input.addEventListener('change', function () {
        var item = input.closest('.form-item');
        if (item) item.classList.remove('has-error');
      });
    });
  }

  function showError(input, message) {
    var item = input.closest('.form-item');
    if (!item) return;
    item.classList.add('has-error');
    var err = item.querySelector('.form-error');
    if (err && message) err.textContent = message;
    input.focus();
  }

  function validateForm(form) {
    var valid = true;
    var firstError = null;
    form.querySelectorAll('[data-rule]').forEach(function (input) {
      if (!valid && firstError) return; // 只定位第一个错误
      var rules = (input.getAttribute('data-rule') || '').split('|');
      var value = (input.value || '').trim();
      var ok = true;
      var errMsg = '';

      rules.forEach(function (rule) {
        if (!ok) return;
        var name = rule.split(':')[0];
        var param = rule.split(':')[1];
        switch (name) {
          case 'required':
            ok = value !== '';
            errMsg = input.getAttribute('data-error') || '该项为必填项';
            break;
          case 'minLength':
            ok = value.length >= parseInt(param, 10);
            errMsg = input.getAttribute('data-error-minLength') || '长度不能少于 ' + param + ' 位';
            break;
          case 'mobile':
            ok = value === '' || isMobile(value);
            errMsg = input.getAttribute('data-error-mobile') || '手机号格式不正确';
            break;
          case 'email':
            ok = value === '' || isEmail(value);
            errMsg = input.getAttribute('data-error-email') || '邮箱格式不正确';
            break;
          case 'integer':
            ok = /^\d+$/.test(value);
            errMsg = input.getAttribute('data-error-integer') || '请输入正整数';
            break;
          default:
            break;
        }
      });

      if (!ok) {
        valid = false;
        if (!firstError) {
          firstError = input;
          showError(input, errMsg);
        }
      }
    });
    return valid;
  }

  /* ---------------- 菜单交互 ---------------- */
  function initMenu() {
    // 折叠/展开侧边栏
    var toggle = document.getElementById('toggleSidebar');
    if (toggle) {
      toggle.addEventListener('click', function () {
        document.body.classList.toggle('sidebar-collapsed');
      });
    }

    // 模块组展开/收起
    document.querySelectorAll('.menu-group-title').forEach(function (title) {
      title.addEventListener('click', function () {
        var group = title.parentElement;
        var isOpen = group.classList.contains('open');
        // 手风琴：关闭其他分组
        var siblings = group.parentElement.querySelectorAll('.menu-group.open');
        siblings.forEach(function (s) { if (s !== group) s.classList.remove('open'); });
        group.classList.toggle('open', !isOpen);
      });
    });

    // 当前页自动展开所在分组
    document.querySelectorAll('.menu-group').forEach(function (group) {
      var hasActive = group.querySelector('.menu-sub-link.active');
      if (hasActive) group.classList.add('open');
    });

    // 用户下拉菜单
    var userBox = document.getElementById('userBox');
    if (userBox) {
      userBox.addEventListener('click', function (e) {
        e.stopPropagation();
        userBox.classList.toggle('open');
      });
      document.addEventListener('click', function () {
        if (userBox.classList.contains('open')) userBox.classList.remove('open');
      });
    }
  }

  /* ---------------- 初始化 ---------------- */
  function init() {
    injectIcons();
    initMenu();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  /* ---------------- 全局导出 ---------------- */
  global.AdminUI = {
    toast: toast,
    confirm: confirm,
    alert: alert,
    validateForm: validateForm,
    bindClearError: bindClearError,
    showError: showError
  };

})(window);
