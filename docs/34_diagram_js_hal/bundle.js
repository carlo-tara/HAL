(() => {
  // node_modules/didi/dist/index.js
  var CLASS_PATTERN = /^class[ {]/;
  function isClass(fn) {
    return CLASS_PATTERN.test(fn.toString());
  }
  function isArray(obj) {
    return Array.isArray(obj);
  }
  function hasOwnProp(obj, prop) {
    return Object.prototype.hasOwnProperty.call(obj, prop);
  }
  function annotate(...args) {
    if (args.length === 1 && isArray(args[0])) {
      args = args[0];
    }
    args = [...args];
    const fn = args.pop();
    fn.$inject = args;
    return fn;
  }
  var CONSTRUCTOR_ARGS = /constructor\s*[^(]*\(\s*([^)]*)\)/m;
  var FN_ARGS = /^(?:async\s+)?(?:function\s*[^(]*)?(?:\(\s*([^)]*)\)|(\w+))/m;
  var FN_ARG = /\/\*([^*]*)\*\//m;
  function parseAnnotations(fn) {
    if (typeof fn !== "function") {
      throw new Error(`Cannot annotate "${fn}". Expected a function!`);
    }
    const match = fn.toString().match(isClass(fn) ? CONSTRUCTOR_ARGS : FN_ARGS);
    if (!match) {
      return [];
    }
    const args = match[1] || match[2];
    return args && args.split(",").map((arg) => {
      const argMatch = arg.match(FN_ARG);
      const [argName, defaultValue] = arg.replace(FN_ARG, "").split("=");
      const name = (argMatch && argMatch[1] || argName).trim();
      return defaultValue !== void 0 && !name.endsWith("?") ? name + "?" : name;
    }) || [];
  }
  function Injector(modules, _parent) {
    const parent = _parent || /** @type InjectorContext */
    {
      get: function(name, strict) {
        if (strict === false) {
          return void 0;
        }
        currentlyResolving.push(name);
        throw error(`No provider for "${name}"!`);
      }
    };
    const currentlyResolving = [];
    const providers = this._providers = Object.create(parent._providers || null);
    const instances = this._instances = /* @__PURE__ */ Object.create(null);
    const self = instances.injector = this;
    const error = function(msg) {
      const stack = currentlyResolving.join(" -> ");
      currentlyResolving.length = 0;
      return new Error(stack ? `${msg} (Resolving: ${stack})` : msg);
    };
    function get(name, strict) {
      const optionalIdx = name.lastIndexOf("?");
      if (optionalIdx !== -1) {
        const pivot = get(name.slice(0, optionalIdx), false);
        const path = name.slice(optionalIdx + 2);
        if (path && pivot == null) {
          return void 0;
        }
        return path ? path.split(".").reduce((pivot2, key) => pivot2[key], pivot) : pivot;
      }
      if (!providers[name] && name.includes(".")) {
        const parts = name.split(".");
        let pivot = get(
          /** @type { string } */
          parts.shift(),
          strict
        );
        while (parts.length) {
          const key = (
            /** @type { string } */
            parts.shift()
          );
          pivot = strict === false ? pivot?.[key] : pivot[key];
        }
        return pivot;
      }
      if (hasOwnProp(instances, name)) {
        return instances[name];
      }
      if (hasOwnProp(providers, name)) {
        if (currentlyResolving.indexOf(name) !== -1) {
          currentlyResolving.push(name);
          throw error("Cannot resolve circular dependency!");
        }
        currentlyResolving.push(name);
        instances[name] = providers[name][0](providers[name][1]);
        currentlyResolving.pop();
        return instances[name];
      }
      return parent.get(name, strict);
    }
    function fnDef(fn, locals) {
      if (typeof locals === "undefined") {
        locals = {};
      }
      if (typeof fn !== "function") {
        if (isArray(fn)) {
          fn = annotate(fn.slice());
        } else {
          throw error(`Cannot invoke "${fn}". Expected a function!`);
        }
      }
      const inject = fn.$inject || parseAnnotations(fn);
      const dependencies = inject.map((dep) => {
        const local = dep.replace(/\?$/, "");
        return hasOwnProp(locals, local) ? locals[local] : get(dep);
      });
      return {
        fn,
        dependencies
      };
    }
    function instantiate(type) {
      const {
        fn,
        dependencies
      } = fnDef(type);
      const Constructor = Function.prototype.bind.call(fn, null, ...dependencies);
      return new Constructor();
    }
    function invoke(func, context, locals) {
      const {
        fn,
        dependencies
      } = fnDef(func, locals);
      return fn.apply(context, dependencies);
    }
    function createPrivateInjectorFactory(childInjector) {
      return annotate((key) => childInjector.get(key));
    }
    function createChild(modules2, forceNewInstances) {
      if (forceNewInstances && forceNewInstances.length) {
        const fromParentModule = /* @__PURE__ */ Object.create(null);
        const matchedScopes = /* @__PURE__ */ Object.create(null);
        const privateInjectorsCache = [];
        const privateChildInjectors = [];
        const privateChildFactories = [];
        let provider;
        let cacheIdx;
        let privateChildInjector;
        let privateChildInjectorFactory;
        for (let name in providers) {
          provider = providers[name];
          if (forceNewInstances.indexOf(name) !== -1) {
            if (provider[2] === "private") {
              cacheIdx = privateInjectorsCache.indexOf(provider[3]);
              if (cacheIdx === -1) {
                privateChildInjector = provider[3].createChild([], forceNewInstances);
                privateChildInjectorFactory = createPrivateInjectorFactory(privateChildInjector);
                privateInjectorsCache.push(provider[3]);
                privateChildInjectors.push(privateChildInjector);
                privateChildFactories.push(privateChildInjectorFactory);
                fromParentModule[name] = [privateChildInjectorFactory, name, "private", privateChildInjector];
              } else {
                fromParentModule[name] = [privateChildFactories[cacheIdx], name, "private", privateChildInjectors[cacheIdx]];
              }
            } else {
              fromParentModule[name] = [provider[2], provider[1]];
            }
            matchedScopes[name] = true;
          }
          if ((provider[2] === "factory" || provider[2] === "type") && provider[1].$scope) {
            forceNewInstances.forEach((scope) => {
              if (provider[1].$scope.indexOf(scope) !== -1) {
                fromParentModule[name] = [provider[2], provider[1]];
                matchedScopes[scope] = true;
              }
            });
          }
        }
        forceNewInstances.forEach((scope) => {
          if (!matchedScopes[scope]) {
            throw new Error('No provider for "' + scope + '". Cannot use provider from the parent!');
          }
        });
        modules2.unshift(fromParentModule);
      }
      return new Injector(modules2, self);
    }
    const factoryMap = {
      factory: invoke,
      type: instantiate,
      value: function(value) {
        return value;
      }
    };
    function createInitializer(moduleDefinition, injector) {
      const initializers = moduleDefinition.__init__ || [];
      return function() {
        initializers.forEach((initializer) => {
          if (typeof initializer === "string") {
            injector.get(initializer);
          } else {
            injector.invoke(initializer);
          }
        });
      };
    }
    function loadModule(moduleDefinition) {
      const moduleExports = moduleDefinition.__exports__;
      if (moduleExports) {
        const nestedModules = moduleDefinition.__modules__;
        const clonedModule = Object.keys(moduleDefinition).reduce((clonedModule2, key) => {
          if (key !== "__exports__" && key !== "__modules__" && key !== "__init__" && key !== "__depends__") {
            clonedModule2[key] = moduleDefinition[key];
          }
          return clonedModule2;
        }, /* @__PURE__ */ Object.create(null));
        const childModules = (nestedModules || []).concat(clonedModule);
        const privateInjector = createChild(childModules);
        const getFromPrivateInjector = annotate(function(key) {
          return privateInjector.get(key);
        });
        moduleExports.forEach(function(key) {
          providers[key] = [getFromPrivateInjector, key, "private", privateInjector];
        });
        const initializers = (moduleDefinition.__init__ || []).slice();
        initializers.unshift(function() {
          privateInjector.init();
        });
        moduleDefinition = Object.assign({}, moduleDefinition, {
          __init__: initializers
        });
        return createInitializer(moduleDefinition, privateInjector);
      }
      Object.keys(moduleDefinition).forEach(function(key) {
        if (key === "__init__" || key === "__depends__") {
          return;
        }
        const typeDeclaration = (
          /** @type { TypedDeclaration } */
          moduleDefinition[key]
        );
        if (typeDeclaration[2] === "private") {
          providers[key] = typeDeclaration;
          return;
        }
        const type = typeDeclaration[0];
        const value = typeDeclaration[1];
        providers[key] = [factoryMap[type], arrayUnwrap(type, value), type];
      });
      return createInitializer(moduleDefinition, self);
    }
    function resolveDependencies(moduleDefinitions, moduleDefinition) {
      if (moduleDefinitions.indexOf(moduleDefinition) !== -1) {
        return moduleDefinitions;
      }
      moduleDefinitions = (moduleDefinition.__depends__ || []).reduce(resolveDependencies, moduleDefinitions);
      if (moduleDefinitions.indexOf(moduleDefinition) !== -1) {
        return moduleDefinitions;
      }
      return moduleDefinitions.concat(moduleDefinition);
    }
    function bootstrap2(moduleDefinitions) {
      const initializers = moduleDefinitions.reduce(resolveDependencies, []).map(loadModule);
      let initialized = false;
      return function() {
        if (initialized) {
          return;
        }
        initialized = true;
        initializers.forEach((initializer) => initializer());
      };
    }
    this.get = get;
    this.invoke = invoke;
    this.instantiate = instantiate;
    this.createChild = createChild;
    this.init = bootstrap2(modules);
  }
  function arrayUnwrap(type, value) {
    if (type !== "value" && isArray(value)) {
      value = annotate(value.slice());
    }
    return value;
  }

  // node_modules/inherits-browser/dist/index.es.js
  function e(e2, t) {
    t && (e2.super_ = t, e2.prototype = Object.create(t.prototype, { constructor: { value: e2, enumerable: false, writable: true, configurable: true } }));
  }

  // node_modules/diagram-js/lib/draw/BaseRenderer.js
  var DEFAULT_RENDER_PRIORITY = 1e3;
  function BaseRenderer(eventBus, renderPriority) {
    var self = this;
    renderPriority = renderPriority || DEFAULT_RENDER_PRIORITY;
    eventBus.on(["render.shape", "render.connection"], renderPriority, function(evt, context) {
      var type = evt.type, element = context.element, visuals = context.gfx, attrs = context.attrs;
      if (self.canRender(element)) {
        if (type === "render.shape") {
          return self.drawShape(visuals, element, attrs);
        } else {
          return self.drawConnection(visuals, element, attrs);
        }
      }
    });
    eventBus.on(["render.getShapePath", "render.getConnectionPath"], renderPriority, function(evt, element) {
      if (self.canRender(element)) {
        if (evt.type === "render.getShapePath") {
          return self.getShapePath(element);
        } else {
          return self.getConnectionPath(element);
        }
      }
    });
  }
  BaseRenderer.prototype.canRender = function(element) {
  };
  BaseRenderer.prototype.drawShape = function(visuals, shape) {
  };
  BaseRenderer.prototype.drawConnection = function(visuals, connection) {
  };
  BaseRenderer.prototype.getShapePath = function(shape) {
  };
  BaseRenderer.prototype.getConnectionPath = function(connection) {
  };

  // node_modules/min-dash/dist/index.js
  var nativeToString = Object.prototype.toString;
  var nativeHasOwnProperty = Object.prototype.hasOwnProperty;
  function isUndefined(obj) {
    return obj === void 0;
  }
  function isNil(obj) {
    return obj == null;
  }
  function isArray2(obj) {
    return nativeToString.call(obj) === "[object Array]";
  }
  function isNumber(obj) {
    return nativeToString.call(obj) === "[object Number]";
  }
  function isFunction(obj) {
    const tag = nativeToString.call(obj);
    return tag === "[object Function]" || tag === "[object AsyncFunction]" || tag === "[object GeneratorFunction]" || tag === "[object AsyncGeneratorFunction]" || tag === "[object Proxy]";
  }
  function has(target, key) {
    return !isNil(target) && nativeHasOwnProperty.call(target, key);
  }
  function find(collection, matcher) {
    const matchFn = toMatcher(matcher);
    let match;
    forEach(collection, function(val, key) {
      if (matchFn(val, key)) {
        match = val;
        return false;
      }
    });
    return match;
  }
  function forEach(collection, iterator) {
    let val, result;
    if (isUndefined(collection)) {
      return;
    }
    const convertKey = isArray2(collection) ? toNum : identity;
    for (let key in collection) {
      if (has(collection, key)) {
        val = collection[key];
        result = iterator(val, convertKey(key));
        if (result === false) {
          return val;
        }
      }
    }
  }
  function reduce(collection, iterator, result) {
    forEach(collection, function(value, idx) {
      result = iterator(result, value, idx);
    });
    return result;
  }
  function every(collection, matcher) {
    return !!reduce(collection, function(matches, val, key) {
      return matches && matcher(val, key);
    }, true);
  }
  function toMatcher(matcher) {
    return isFunction(matcher) ? matcher : (e2) => {
      return e2 === matcher;
    };
  }
  function identity(arg) {
    return arg;
  }
  function toNum(arg) {
    return Number(arg);
  }
  function debounce(fn, timeout) {
    let timer;
    let lastArgs;
    let lastThis;
    let lastNow;
    function fire(force) {
      let now = Date.now();
      let scheduledDiff = force ? 0 : lastNow + timeout - now;
      if (scheduledDiff > 0) {
        return schedule(scheduledDiff);
      }
      fn.apply(lastThis, lastArgs);
      clear2();
    }
    function schedule(timeout2) {
      timer = setTimeout(fire, timeout2);
    }
    function clear2() {
      if (timer) {
        clearTimeout(timer);
      }
      timer = lastNow = lastArgs = lastThis = void 0;
    }
    function flush() {
      if (timer) {
        fire(true);
      }
      clear2();
    }
    function callback(...args) {
      lastNow = Date.now();
      lastArgs = args;
      lastThis = this;
      if (!timer) {
        schedule(timeout);
      }
    }
    callback.flush = flush;
    callback.cancel = clear2;
    return callback;
  }
  function bind(fn, target) {
    return fn.bind(target);
  }
  function assign(target, ...others) {
    return Object.assign(target, ...others);
  }

  // node_modules/tiny-svg/dist/index.js
  function ensureImported(element, target) {
    if (element.ownerDocument !== target.ownerDocument) {
      try {
        return target.ownerDocument.importNode(element, true);
      } catch (e2) {
      }
    }
    return element;
  }
  function appendTo(element, target) {
    return target.appendChild(ensureImported(element, target));
  }
  function append(target, node3) {
    appendTo(node3, target);
    return target;
  }
  var LENGTH_ATTR = 2;
  var CSS_PROPERTIES = {
    "alignment-baseline": 1,
    "baseline-shift": 1,
    "clip": 1,
    "clip-path": 1,
    "clip-rule": 1,
    "color": 1,
    "color-interpolation": 1,
    "color-interpolation-filters": 1,
    "color-profile": 1,
    "color-rendering": 1,
    "cursor": 1,
    "direction": 1,
    "display": 1,
    "dominant-baseline": 1,
    "enable-background": 1,
    "fill": 1,
    "fill-opacity": 1,
    "fill-rule": 1,
    "filter": 1,
    "flood-color": 1,
    "flood-opacity": 1,
    "font": 1,
    "font-family": 1,
    "font-size": LENGTH_ATTR,
    "font-size-adjust": 1,
    "font-stretch": 1,
    "font-style": 1,
    "font-variant": 1,
    "font-weight": 1,
    "glyph-orientation-horizontal": 1,
    "glyph-orientation-vertical": 1,
    "image-rendering": 1,
    "kerning": 1,
    "letter-spacing": 1,
    "lighting-color": 1,
    "marker": 1,
    "marker-end": 1,
    "marker-mid": 1,
    "marker-start": 1,
    "mask": 1,
    "opacity": 1,
    "overflow": 1,
    "pointer-events": 1,
    "shape-rendering": 1,
    "stop-color": 1,
    "stop-opacity": 1,
    "stroke": 1,
    "stroke-dasharray": 1,
    "stroke-dashoffset": 1,
    "stroke-linecap": 1,
    "stroke-linejoin": 1,
    "stroke-miterlimit": 1,
    "stroke-opacity": 1,
    "stroke-width": LENGTH_ATTR,
    "text-anchor": 1,
    "text-decoration": 1,
    "text-rendering": 1,
    "unicode-bidi": 1,
    "visibility": 1,
    "word-spacing": 1,
    "writing-mode": 1
  };
  function getAttribute(node3, name) {
    if (CSS_PROPERTIES[name]) {
      return node3.style[name];
    } else {
      return node3.getAttributeNS(null, name);
    }
  }
  function setAttribute(node3, name, value) {
    var hyphenated = name.replace(/([a-z])([A-Z])/g, "$1-$2").toLowerCase();
    var type = CSS_PROPERTIES[hyphenated];
    if (type) {
      if (type === LENGTH_ATTR && typeof value === "number") {
        value = String(value) + "px";
      }
      node3.style[hyphenated] = value;
    } else {
      node3.setAttributeNS(null, name, value);
    }
  }
  function setAttributes(node3, attrs) {
    var names = Object.keys(attrs), i, name;
    for (i = 0, name; name = names[i]; i++) {
      setAttribute(node3, name, attrs[name]);
    }
  }
  function attr(node3, name, value) {
    if (typeof name === "string") {
      if (value !== void 0) {
        setAttribute(node3, name, value);
      } else {
        return getAttribute(node3, name);
      }
    } else {
      setAttributes(node3, name);
    }
    return node3;
  }
  var toString = Object.prototype.toString;
  function classes(el) {
    return new ClassList(el);
  }
  function ClassList(el) {
    if (!el || !el.nodeType) {
      throw new Error("A DOM element reference is required");
    }
    this.el = el;
    this.list = el.classList;
  }
  ClassList.prototype.add = function(name) {
    this.list.add(name);
    return this;
  };
  ClassList.prototype.remove = function(name) {
    if ("[object RegExp]" == toString.call(name)) {
      return this.removeMatching(name);
    }
    this.list.remove(name);
    return this;
  };
  ClassList.prototype.removeMatching = function(re) {
    const arr = this.array();
    for (let i = 0; i < arr.length; i++) {
      if (re.test(arr[i])) {
        this.remove(arr[i]);
      }
    }
    return this;
  };
  ClassList.prototype.toggle = function(name, force) {
    if ("undefined" !== typeof force) {
      if (force !== this.list.toggle(name, force)) {
        this.list.toggle(name);
      }
    } else {
      this.list.toggle(name);
    }
    return this;
  };
  ClassList.prototype.array = function() {
    return Array.from(this.list);
  };
  ClassList.prototype.has = ClassList.prototype.contains = function(name) {
    return this.list.contains(name);
  };
  var ns = {
    svg: "http://www.w3.org/2000/svg"
  };
  var SVG_START = '<svg xmlns="' + ns.svg + '"';
  function parse(svg) {
    var unwrap = false;
    if (svg.substring(0, 4) === "<svg") {
      if (svg.indexOf(ns.svg) === -1) {
        svg = SVG_START + svg.substring(4);
      }
    } else {
      svg = SVG_START + ">" + svg + "</svg>";
      unwrap = true;
    }
    var parsed = parseDocument(svg);
    if (!unwrap) {
      return parsed;
    }
    var fragment = document.createDocumentFragment();
    var parent = parsed.firstChild;
    while (parent.firstChild) {
      fragment.appendChild(parent.firstChild);
    }
    return fragment;
  }
  function parseDocument(svg) {
    var parser;
    parser = new DOMParser();
    parser.async = false;
    return parser.parseFromString(svg, "text/xml");
  }
  function create(name, attrs) {
    var element;
    name = name.trim();
    if (name.charAt(0) === "<") {
      element = parse(name).firstChild;
      element = document.importNode(element, true);
    } else {
      element = document.createElementNS(ns.svg, name);
    }
    if (attrs) {
      attr(element, attrs);
    }
    return element;
  }
  var node = null;
  function getNode() {
    if (node === null) {
      node = create("svg");
    }
    return node;
  }
  function extend(object, props) {
    var i, k, keys = Object.keys(props);
    for (i = 0; k = keys[i]; i++) {
      object[k] = props[k];
    }
    return object;
  }
  function createMatrix(a, b, c, d, e2, f) {
    var matrix = getNode().createSVGMatrix();
    switch (arguments.length) {
      case 0:
        return matrix;
      case 1:
        return extend(matrix, a);
      case 6:
        return extend(matrix, {
          a,
          b,
          c,
          d,
          e: e2,
          f
        });
    }
  }
  function createTransform(matrix) {
    if (matrix) {
      return getNode().createSVGTransformFromMatrix(matrix);
    } else {
      return getNode().createSVGTransform();
    }
  }
  function remove(element) {
    var parent = element.parentNode;
    if (parent) {
      parent.removeChild(element);
    }
    return element;
  }
  function wrapMatrix(transformList, transform2) {
    if (transform2 instanceof SVGMatrix) {
      return transformList.createSVGTransformFromMatrix(transform2);
    }
    return transform2;
  }
  function setTransforms(transformList, transforms) {
    var i, t;
    transformList.clear();
    for (i = 0; t = transforms[i]; i++) {
      transformList.appendItem(wrapMatrix(transformList, t));
    }
  }
  function transform(node3, transforms) {
    var transformList = node3.transform.baseVal;
    if (transforms) {
      if (!Array.isArray(transforms)) {
        transforms = [transforms];
      }
      setTransforms(transformList, transforms);
    }
    return transformList.consolidate();
  }

  // node_modules/diagram-js/lib/util/RenderUtil.js
  function componentsToPath(elements) {
    return elements.flat().join(",").replace(/,?([A-Za-z]),?/g, "$1");
  }
  function move(point) {
    return ["M", point.x, point.y];
  }
  function lineTo(point) {
    return ["L", point.x, point.y];
  }
  function curveTo(p1, p2, p3) {
    return ["C", p1.x, p1.y, p2.x, p2.y, p3.x, p3.y];
  }
  function drawPath(waypoints, cornerRadius) {
    const pointCount = waypoints.length;
    const path = [move(waypoints[0])];
    for (let i = 1; i < pointCount; i++) {
      const pointBefore = waypoints[i - 1];
      const point = waypoints[i];
      const pointAfter = waypoints[i + 1];
      if (!pointAfter || !cornerRadius) {
        path.push(lineTo(point));
        continue;
      }
      const effectiveRadius = Math.min(
        cornerRadius,
        vectorLength(point.x - pointBefore.x, point.y - pointBefore.y),
        vectorLength(pointAfter.x - point.x, pointAfter.y - point.y)
      );
      if (!effectiveRadius) {
        path.push(lineTo(point));
        continue;
      }
      const beforePoint = getPointAtLength(point, pointBefore, effectiveRadius);
      const beforePoint2 = getPointAtLength(point, pointBefore, effectiveRadius * 0.5);
      const afterPoint = getPointAtLength(point, pointAfter, effectiveRadius);
      const afterPoint2 = getPointAtLength(point, pointAfter, effectiveRadius * 0.5);
      path.push(lineTo(beforePoint));
      path.push(curveTo(beforePoint2, afterPoint2, afterPoint));
    }
    return path;
  }
  function getPointAtLength(start, end, length) {
    const deltaX = end.x - start.x;
    const deltaY = end.y - start.y;
    const totalLength = vectorLength(deltaX, deltaY);
    const percent = length / totalLength;
    return {
      x: start.x + deltaX * percent,
      y: start.y + deltaY * percent
    };
  }
  function vectorLength(x, y) {
    return Math.sqrt(Math.pow(x, 2) + Math.pow(y, 2));
  }
  function createLine(points, attrs, radius) {
    if (isNumber(attrs)) {
      radius = attrs;
      attrs = null;
    }
    if (!attrs) {
      attrs = {};
    }
    const line = create("path", attrs);
    if (isNumber(radius)) {
      line.dataset.cornerRadius = String(radius);
    }
    return updateLine(line, points);
  }
  function updateLine(gfx, points) {
    const cornerRadius = parseInt(gfx.dataset.cornerRadius, 10) || 0;
    attr(gfx, {
      d: componentsToPath(drawPath(points, cornerRadius))
    });
    return gfx;
  }

  // node_modules/diagram-js/lib/util/Elements.js
  function getBBox(elements, stopRecursion) {
    stopRecursion = !!stopRecursion;
    if (!isArray2(elements)) {
      elements = [elements];
    }
    var minX, minY, maxX, maxY;
    forEach(elements, function(element) {
      var bbox = element;
      if (element.waypoints && !stopRecursion) {
        bbox = getBBox(element.waypoints, true);
      }
      var x = bbox.x, y = bbox.y, height = bbox.height || 0, width = bbox.width || 0;
      if (x < minX || minX === void 0) {
        minX = x;
      }
      if (y < minY || minY === void 0) {
        minY = y;
      }
      if (x + width > maxX || maxX === void 0) {
        maxX = x + width;
      }
      if (y + height > maxY || maxY === void 0) {
        maxY = y + height;
      }
    });
    return {
      x: minX,
      y: minY,
      height: maxY - minY,
      width: maxX - minX
    };
  }
  function getType(element) {
    if ("waypoints" in element) {
      return "connection";
    }
    if ("x" in element) {
      return "shape";
    }
    return "root";
  }
  function isFrameElement(element) {
    return !!(element && element.isFrame);
  }

  // node_modules/diagram-js/lib/draw/DefaultRenderer.js
  var DEFAULT_RENDER_PRIORITY2 = 1;
  function DefaultRenderer(eventBus, styles) {
    BaseRenderer.call(this, eventBus, DEFAULT_RENDER_PRIORITY2);
    this.CONNECTION_STYLE = styles.style(["no-fill"], { strokeWidth: 5, stroke: "fuchsia" });
    this.SHAPE_STYLE = styles.style({ fill: "white", stroke: "fuchsia", strokeWidth: 2 });
    this.FRAME_STYLE = styles.style(["no-fill"], { stroke: "fuchsia", strokeDasharray: 4, strokeWidth: 2 });
  }
  e(DefaultRenderer, BaseRenderer);
  DefaultRenderer.prototype.canRender = function() {
    return true;
  };
  DefaultRenderer.prototype.drawShape = function drawShape(visuals, element, attrs) {
    var rect = create("rect");
    attr(rect, {
      x: 0,
      y: 0,
      width: element.width || 0,
      height: element.height || 0
    });
    if (isFrameElement(element)) {
      attr(rect, assign({}, this.FRAME_STYLE, attrs || {}));
    } else {
      attr(rect, assign({}, this.SHAPE_STYLE, attrs || {}));
    }
    append(visuals, rect);
    return rect;
  };
  DefaultRenderer.prototype.drawConnection = function drawConnection(visuals, connection, attrs) {
    var line = createLine(connection.waypoints, assign({}, this.CONNECTION_STYLE, attrs || {}));
    append(visuals, line);
    return line;
  };
  DefaultRenderer.prototype.getShapePath = function getShapePath(shape) {
    var x = shape.x, y = shape.y, width = shape.width, height = shape.height;
    var shapePath = [
      ["M", x, y],
      ["l", width, 0],
      ["l", 0, height],
      ["l", -width, 0],
      ["z"]
    ];
    return componentsToPath(shapePath);
  };
  DefaultRenderer.prototype.getConnectionPath = function getConnectionPath(connection) {
    var waypoints = connection.waypoints;
    var idx, point, connectionPath = [];
    for (idx = 0; point = waypoints[idx]; idx++) {
      point = point.original || point;
      connectionPath.push([idx === 0 ? "M" : "L", point.x, point.y]);
    }
    return componentsToPath(connectionPath);
  };
  DefaultRenderer.$inject = ["eventBus", "styles"];

  // node_modules/diagram-js/lib/draw/Styles.js
  function Styles() {
    var defaultTraits = {
      "no-fill": {
        fill: "none"
      },
      "no-border": {
        strokeOpacity: 0
      },
      "no-events": {
        pointerEvents: "none"
      }
    };
    var self = this;
    this.cls = function(className, traits, additionalAttrs) {
      var attrs = this.style(traits, additionalAttrs);
      return assign(attrs, { "class": className });
    };
    this.style = function(traits, additionalAttrs) {
      if (!isArray2(traits) && !additionalAttrs) {
        additionalAttrs = traits;
        traits = [];
      }
      var attrs = reduce(traits, function(attrs2, t) {
        return assign(attrs2, defaultTraits[t] || {});
      }, {});
      return additionalAttrs ? assign(attrs, additionalAttrs) : attrs;
    };
    this.computeStyle = function(custom, traits, defaultStyles) {
      if (!isArray2(traits)) {
        defaultStyles = traits;
        traits = [];
      }
      return self.style(traits || [], assign({}, defaultStyles, custom || {}));
    };
  }

  // node_modules/diagram-js/lib/draw/index.js
  var draw_default = {
    __init__: ["defaultRenderer"],
    defaultRenderer: ["type", DefaultRenderer],
    styles: ["type", Styles]
  };

  // node_modules/min-dom/dist/index.js
  function assign2(element, ...styleSources) {
    const target = element.style;
    forEach(styleSources, function(style) {
      if (!style) {
        return;
      }
      forEach(style, function(value, key) {
        target[key] = value;
      });
    });
    return element;
  }
  function attr2(el, name, val) {
    if (arguments.length == 2) {
      return el.getAttribute(name);
    }
    if (val === null) {
      return el.removeAttribute(name);
    }
    el.setAttribute(name, val);
    return el;
  }
  var toString2 = Object.prototype.toString;
  function ClassList2(el) {
    if (!el || !el.nodeType) {
      throw new Error("A DOM element reference is required");
    }
    this.el = el;
    this.list = el.classList;
  }
  ClassList2.prototype.add = function(name) {
    this.list.add(name);
    return this;
  };
  ClassList2.prototype.remove = function(name) {
    if ("[object RegExp]" == toString2.call(name)) {
      return this.removeMatching(name);
    }
    this.list.remove(name);
    return this;
  };
  ClassList2.prototype.removeMatching = function(re) {
    const arr = this.array();
    for (let i = 0; i < arr.length; i++) {
      if (re.test(arr[i])) {
        this.remove(arr[i]);
      }
    }
    return this;
  };
  ClassList2.prototype.toggle = function(name, force) {
    if ("undefined" !== typeof force) {
      if (force !== this.list.toggle(name, force)) {
        this.list.toggle(name);
      }
    } else {
      this.list.toggle(name);
    }
    return this;
  };
  ClassList2.prototype.array = function() {
    return Array.from(this.list);
  };
  ClassList2.prototype.has = ClassList2.prototype.contains = function(name) {
    return this.list.contains(name);
  };
  function clear(element) {
    var child;
    while (child = element.firstChild) {
      element.removeChild(child);
    }
    return element;
  }
  var componentEvent = {};
  var hasRequiredComponentEvent;
  function requireComponentEvent() {
    if (hasRequiredComponentEvent) return componentEvent;
    hasRequiredComponentEvent = 1;
    var bind2, unbind, prefix;
    function detect() {
      bind2 = window.addEventListener ? "addEventListener" : "attachEvent";
      unbind = window.removeEventListener ? "removeEventListener" : "detachEvent";
      prefix = bind2 !== "addEventListener" ? "on" : "";
    }
    componentEvent.bind = function(el, type, fn, capture) {
      if (!bind2) detect();
      el[bind2](prefix + type, fn, capture || false);
      return fn;
    };
    componentEvent.unbind = function(el, type, fn, capture) {
      if (!unbind) detect();
      el[unbind](prefix + type, fn, capture || false);
      return fn;
    };
    return componentEvent;
  }
  var componentEventExports = requireComponentEvent();

  // node_modules/diagram-js/lib/util/Collections.js
  function remove2(collection, element) {
    if (!collection || !element) {
      return -1;
    }
    var idx = collection.indexOf(element);
    if (idx !== -1) {
      collection.splice(idx, 1);
    }
    return idx;
  }
  function add(collection, element, idx) {
    if (!collection || !element) {
      return;
    }
    if (typeof idx !== "number") {
      idx = -1;
    }
    var currentIdx = collection.indexOf(element);
    if (currentIdx !== -1) {
      if (currentIdx === idx) {
        return;
      } else {
        if (idx !== -1) {
          collection.splice(currentIdx, 1);
        } else {
          return;
        }
      }
    }
    if (idx !== -1) {
      collection.splice(idx, 0, element);
    } else {
      collection.push(element);
    }
  }

  // node_modules/path-intersection/intersect.js
  var math = Math;
  var PI = math.PI;
  var mmin = math.min;
  var mmax = math.max;
  var pow = math.pow;
  var abs = math.abs;
  var arcNumber = "-?(?:\\d+\\.?\\d*|\\.\\d+)(?:[eE][-+]?\\d+)?";
  var arcSeparator = "[\\s]*,?[\\s]*";
  var arcValues = new RegExp(
    "(?=(" + arcNumber + "))\\1" + arcSeparator + "(?=(" + arcNumber + "))\\2" + arcSeparator + "(?=(" + arcNumber + "))\\3" + arcSeparator + "([01])" + arcSeparator + "([01])" + arcSeparator + "(?=(" + arcNumber + "))\\6" + arcSeparator + "(?=(" + arcNumber + "))\\7" + arcSeparator,
    "g"
  );

  // node_modules/diagram-js/lib/layout/LayoutUtil.js
  function asTRBL(bounds) {
    return {
      top: bounds.y,
      right: bounds.x + (bounds.width || 0),
      bottom: bounds.y + (bounds.height || 0),
      left: bounds.x
    };
  }

  // node_modules/diagram-js/lib/core/Canvas.js
  function round(number, resolution) {
    return Math.round(number * resolution) / resolution;
  }
  function ensurePx(number) {
    return isNumber(number) ? number + "px" : number;
  }
  function findRoot(element) {
    while (element.parent) {
      element = element.parent;
    }
    return element;
  }
  function createContainer(options) {
    options = assign({}, { width: "100%", height: "100%" }, options);
    const container = options.container || document.body;
    const parent = document.createElement("div");
    parent.setAttribute("class", "djs-container djs-parent bio-theme-parent");
    assign2(parent, {
      position: "relative",
      overflow: "hidden",
      width: ensurePx(options.width),
      height: ensurePx(options.height)
    });
    container.appendChild(parent);
    return parent;
  }
  function createGroup(parent, cls, childIndex) {
    const group = create("g");
    classes(group).add(cls);
    const index = childIndex !== void 0 ? childIndex : parent.childNodes.length - 1;
    parent.insertBefore(group, parent.childNodes[index] || null);
    return group;
  }
  var BASE_LAYER = "base";
  var PLANE_LAYER_INDEX = 0;
  var UTILITY_LAYER_INDEX = 1;
  var REQUIRED_MODEL_ATTRS = {
    shape: ["x", "y", "width", "height"],
    connection: ["waypoints"]
  };
  function Canvas(config, eventBus, graphicsFactory, elementRegistry) {
    this._eventBus = eventBus;
    this._elementRegistry = elementRegistry;
    this._graphicsFactory = graphicsFactory;
    this._rootsIdx = 0;
    this._layers = {};
    this._planes = [];
    this._rootElement = null;
    this._focused = false;
    this._init(config || {});
  }
  Canvas.$inject = [
    "config.canvas",
    "eventBus",
    "graphicsFactory",
    "elementRegistry"
  ];
  Canvas.prototype._init = function(config) {
    const eventBus = this._eventBus;
    const container = this._container = createContainer(config);
    const svg = this._svg = create("svg");
    attr(svg, {
      width: "100%",
      height: "100%"
    });
    attr2(svg, "tabindex", 0);
    config.autoFocus && eventBus.on("element.hover", () => {
      this.restoreFocus();
    });
    eventBus.on("element.mousedown", 500, (event) => {
      this.focus();
    });
    svg.addEventListener("focusin", () => {
      this._setFocused(true);
    });
    svg.addEventListener("focusout", () => {
      this._setFocused(false);
    });
    svg.addEventListener("mouseover", () => {
      this._eventBus.fire("canvas.mouseover");
    });
    svg.addEventListener("mouseout", () => {
      this._eventBus.fire("canvas.mouseout");
    });
    append(container, svg);
    const viewport = this._viewport = createGroup(svg, "viewport");
    if (config.deferUpdate) {
      this._viewboxChanged = debounce(this._viewboxChanged, 300);
    }
    this._restoreFocus = debounce(this._restoreFocus, 0);
    eventBus.on("diagram.init", () => {
      eventBus.fire("canvas.init", {
        svg,
        viewport
      });
    });
    eventBus.on([
      "shape.added",
      "connection.added",
      "shape.removed",
      "connection.removed",
      "elements.changed",
      "root.set"
    ], () => {
      delete this._cachedViewbox;
    });
    eventBus.on("diagram.destroy", 500, this._destroy, this);
    eventBus.on("diagram.clear", 500, this._clear, this);
  };
  Canvas.prototype._destroy = function() {
    this._restoreFocus.cancel();
    this._eventBus.fire("canvas.destroy", {
      svg: this._svg,
      viewport: this._viewport
    });
    const parent = this._container.parentNode;
    if (parent) {
      parent.removeChild(this._container);
    }
    delete this._svg;
    delete this._container;
    delete this._layers;
    delete this._planes;
    delete this._rootElement;
    delete this._viewport;
  };
  Canvas.prototype._setFocused = function(focused) {
    if (focused == this._focused) {
      return;
    }
    this._focused = focused;
    this._eventBus.fire("canvas.focus.changed", { focused });
  };
  Canvas.prototype._clear = function() {
    const allElements = this._elementRegistry.getAll();
    allElements.forEach((element) => {
      const type = getType(element);
      if (type === "root") {
        this.removeRootElement(element);
      } else {
        this._removeElement(element, type);
      }
    });
    this._planes = [];
    this._rootElement = null;
    delete this._cachedViewbox;
  };
  Canvas.prototype.focus = function() {
    this._svg.focus({ preventScroll: true });
    this._setFocused(true);
  };
  Canvas.prototype.restoreFocus = function() {
    this._restoreFocus();
  };
  Canvas.prototype._restoreFocus = function() {
    if (document.activeElement === document.body) {
      this.focus();
    }
  };
  Canvas.prototype.isFocused = function() {
    return this._focused;
  };
  Canvas.prototype.getDefaultLayer = function() {
    return this.getLayer(BASE_LAYER, PLANE_LAYER_INDEX);
  };
  Canvas.prototype.getLayer = function(name, index) {
    if (!name) {
      throw new Error("must specify a name");
    }
    let layer = this._layers[name];
    if (!layer) {
      layer = this._layers[name] = this._createLayer(name, index);
    }
    if (typeof index !== "undefined" && layer.index !== index) {
      throw new Error("layer <" + name + "> already created at index <" + index + ">");
    }
    return layer.group;
  };
  Canvas.prototype._getChildIndex = function(index) {
    return reduce(this._layers, function(childIndex, layer) {
      if (layer.visible && index >= layer.index) {
        childIndex++;
      }
      return childIndex;
    }, 0);
  };
  Canvas.prototype._createLayer = function(name, index) {
    if (typeof index === "undefined") {
      index = UTILITY_LAYER_INDEX;
    }
    const childIndex = this._getChildIndex(index);
    return {
      group: createGroup(this._viewport, "layer-" + name, childIndex),
      index,
      visible: true
    };
  };
  Canvas.prototype.showLayer = function(name) {
    if (!name) {
      throw new Error("must specify a name");
    }
    const layer = this._layers[name];
    if (!layer) {
      throw new Error("layer <" + name + "> does not exist");
    }
    const viewport = this._viewport;
    const group = layer.group;
    const index = layer.index;
    if (layer.visible) {
      return group;
    }
    const childIndex = this._getChildIndex(index);
    viewport.insertBefore(group, viewport.childNodes[childIndex] || null);
    layer.visible = true;
    return group;
  };
  Canvas.prototype.hideLayer = function(name) {
    if (!name) {
      throw new Error("must specify a name");
    }
    const layer = this._layers[name];
    if (!layer) {
      throw new Error("layer <" + name + "> does not exist");
    }
    const group = layer.group;
    if (!layer.visible) {
      return group;
    }
    remove(group);
    layer.visible = false;
    return group;
  };
  Canvas.prototype._removeLayer = function(name) {
    const layer = this._layers[name];
    if (layer) {
      delete this._layers[name];
      remove(layer.group);
    }
  };
  Canvas.prototype.getActiveLayer = function() {
    const plane = this._findPlaneForRoot(this.getRootElement());
    if (!plane) {
      return null;
    }
    return plane.layer;
  };
  Canvas.prototype.findRoot = function(element) {
    const elements = this._resolveElements(element);
    let root2;
    for (const element2 of elements) {
      const plane = this._findPlaneForRoot(
        findRoot(element2)
      );
      if (!plane) {
        return;
      }
      if (root2 && plane.rootElement !== root2) {
        return void 0;
      }
      root2 = plane.rootElement;
    }
    return root2;
  };
  Canvas.prototype.getRootElements = function() {
    return this._planes.map(function(plane) {
      return plane.rootElement;
    });
  };
  Canvas.prototype._findPlaneForRoot = function(rootElement) {
    return find(this._planes, function(plane) {
      return plane.rootElement === rootElement;
    });
  };
  Canvas.prototype._resolveElement = function(element) {
    if (typeof element === "string") {
      return this._elementRegistry.get(element);
    }
    return element;
  };
  Canvas.prototype._resolveElements = function(elements) {
    if (!isArray2(elements)) {
      elements = [elements];
    }
    return elements.map((element) => this._resolveElement(element)).filter(Boolean);
  };
  Canvas.prototype.getContainer = function() {
    return this._container;
  };
  Canvas.prototype._updateMarker = function(element, marker2, add3) {
    let container;
    element = this._resolveElement(element);
    element.markers = element.markers || /* @__PURE__ */ new Set();
    container = this._elementRegistry._elements[element.id];
    if (!container) {
      return;
    }
    forEach([container.gfx, container.secondaryGfx], function(gfx) {
      if (gfx) {
        if (add3) {
          element.markers.add(marker2);
          classes(gfx).add(marker2);
        } else {
          element.markers.delete(marker2);
          classes(gfx).remove(marker2);
        }
      }
    });
    this._eventBus.fire("element.marker.update", { element, gfx: container.gfx, marker: marker2, add: !!add3 });
  };
  Canvas.prototype.addMarker = function(element, marker2) {
    this._updateMarker(element, marker2, true);
  };
  Canvas.prototype.removeMarker = function(element, marker2) {
    this._updateMarker(element, marker2, false);
  };
  Canvas.prototype.hasMarker = function(element, marker2) {
    element = this._resolveElement(element);
    if (!element.markers) {
      return false;
    }
    return element.markers.has(marker2);
  };
  Canvas.prototype.toggleMarker = function(element, marker2) {
    if (this.hasMarker(element, marker2)) {
      this.removeMarker(element, marker2);
    } else {
      this.addMarker(element, marker2);
    }
  };
  Canvas.prototype.getRootElement = function() {
    const rootElement = this._rootElement;
    if (rootElement || this._planes.length) {
      return rootElement;
    }
    return this.setRootElement(this.addRootElement(null));
  };
  Canvas.prototype.addRootElement = function(rootElement) {
    const idx = this._rootsIdx++;
    if (!rootElement) {
      rootElement = {
        id: "__implicitroot_" + idx,
        children: [],
        isImplicit: true
      };
    }
    const layerName = rootElement.layer = "root-" + idx;
    this._ensureValid("root", rootElement);
    const layer = this.getLayer(layerName, PLANE_LAYER_INDEX);
    this.hideLayer(layerName);
    this._addRoot(rootElement, layer);
    this._planes.push({
      rootElement,
      layer
    });
    return rootElement;
  };
  Canvas.prototype.removeRootElement = function(rootElement) {
    rootElement = this._resolveElement(rootElement);
    const plane = this._findPlaneForRoot(rootElement);
    if (!plane) {
      return;
    }
    this._removeRoot(rootElement);
    this._removeLayer(rootElement.layer);
    this._planes = this._planes.filter(function(plane2) {
      return plane2.rootElement !== rootElement;
    });
    if (this._rootElement === rootElement) {
      this._rootElement = null;
    }
    return rootElement;
  };
  Canvas.prototype.setRootElement = function(rootElement) {
    if (rootElement === this._rootElement) {
      return rootElement;
    }
    let plane;
    if (!rootElement) {
      throw new Error("rootElement required");
    }
    plane = this._findPlaneForRoot(rootElement);
    if (!plane) {
      rootElement = this.addRootElement(rootElement);
    }
    this._setRoot(rootElement);
    return rootElement;
  };
  Canvas.prototype._removeRoot = function(element) {
    const elementRegistry = this._elementRegistry, eventBus = this._eventBus;
    eventBus.fire("root.remove", { element });
    eventBus.fire("root.removed", { element });
    elementRegistry.remove(element);
  };
  Canvas.prototype._addRoot = function(element, gfx) {
    const elementRegistry = this._elementRegistry, eventBus = this._eventBus;
    eventBus.fire("root.add", { element });
    elementRegistry.add(element, gfx);
    eventBus.fire("root.added", { element, gfx });
  };
  Canvas.prototype._setRoot = function(rootElement, layer) {
    const currentRoot = this._rootElement;
    if (currentRoot) {
      this._elementRegistry.updateGraphics(currentRoot, null, true);
      this.hideLayer(currentRoot.layer);
    }
    if (rootElement) {
      if (!layer) {
        layer = this._findPlaneForRoot(rootElement).layer;
      }
      this._elementRegistry.updateGraphics(rootElement, this._svg, true);
      this.showLayer(rootElement.layer);
    }
    this._rootElement = rootElement;
    this._eventBus.fire("root.set", { element: rootElement });
  };
  Canvas.prototype._ensureValid = function(type, element) {
    if (!element.id) {
      throw new Error("element must have an id");
    }
    if (this._elementRegistry.get(element.id)) {
      throw new Error("element <" + element.id + "> already exists");
    }
    const requiredAttrs = REQUIRED_MODEL_ATTRS[type];
    const valid = every(requiredAttrs, function(attr3) {
      return typeof element[attr3] !== "undefined";
    });
    if (!valid) {
      throw new Error(
        "must supply { " + requiredAttrs.join(", ") + " } with " + type
      );
    }
  };
  Canvas.prototype._setParent = function(element, parent, parentIndex) {
    add(parent.children, element, parentIndex);
    element.parent = parent;
  };
  Canvas.prototype._addElement = function(type, element, parent, parentIndex) {
    parent = parent || this.getRootElement();
    const eventBus = this._eventBus, graphicsFactory = this._graphicsFactory;
    this._ensureValid(type, element);
    eventBus.fire(type + ".add", { element, parent });
    this._setParent(element, parent, parentIndex);
    const gfx = graphicsFactory.create(type, element, parentIndex);
    this._elementRegistry.add(element, gfx);
    graphicsFactory.update(type, element, gfx);
    eventBus.fire(type + ".added", { element, gfx });
    return element;
  };
  Canvas.prototype.addShape = function(shape, parent, parentIndex) {
    return this._addElement("shape", shape, parent, parentIndex);
  };
  Canvas.prototype.addConnection = function(connection, parent, parentIndex) {
    return this._addElement("connection", connection, parent, parentIndex);
  };
  Canvas.prototype._removeElement = function(element, type) {
    const elementRegistry = this._elementRegistry, graphicsFactory = this._graphicsFactory, eventBus = this._eventBus;
    element = elementRegistry.get(element.id || element);
    if (!element) {
      return;
    }
    eventBus.fire(type + ".remove", { element });
    graphicsFactory.remove(element);
    remove2(element.parent && element.parent.children, element);
    element.parent = null;
    eventBus.fire(type + ".removed", { element });
    elementRegistry.remove(element);
    return element;
  };
  Canvas.prototype.removeShape = function(shape) {
    return this._removeElement(shape, "shape");
  };
  Canvas.prototype.removeConnection = function(connection) {
    return this._removeElement(connection, "connection");
  };
  Canvas.prototype.getGraphics = function(element, secondary) {
    return this._elementRegistry.getGraphics(element, secondary);
  };
  Canvas.prototype._changeViewbox = function(changeFn) {
    this._eventBus.fire("canvas.viewbox.changing");
    changeFn.apply(this);
    this._cachedViewbox = null;
    this._viewboxChanged();
  };
  Canvas.prototype._viewboxChanged = function() {
    this._eventBus.fire("canvas.viewbox.changed", { viewbox: this.viewbox() });
  };
  Canvas.prototype.viewbox = function(box) {
    if (box === void 0 && this._cachedViewbox) {
      return structuredClone(this._cachedViewbox);
    }
    const viewport = this._viewport, outerBox = this.getSize();
    let innerBox, matrix, activeLayer, transform2, scale, x, y;
    if (!box) {
      activeLayer = this._rootElement ? this.getActiveLayer() : null;
      innerBox = activeLayer && activeLayer.getBBox() || {};
      transform2 = transform(viewport);
      matrix = transform2 ? transform2.matrix : createMatrix();
      scale = round(matrix.a, 1e3);
      x = round(-matrix.e || 0, 1e3);
      y = round(-matrix.f || 0, 1e3);
      box = this._cachedViewbox = {
        x: x ? x / scale : 0,
        y: y ? y / scale : 0,
        width: outerBox.width / scale,
        height: outerBox.height / scale,
        scale,
        inner: {
          width: innerBox.width || 0,
          height: innerBox.height || 0,
          x: innerBox.x || 0,
          y: innerBox.y || 0
        },
        outer: outerBox
      };
      return box;
    } else {
      this._changeViewbox(function() {
        scale = Math.min(outerBox.width / box.width, outerBox.height / box.height);
        const matrix2 = this._svg.createSVGMatrix().scale(scale).translate(-box.x, -box.y);
        transform(viewport, matrix2);
      });
    }
    return box;
  };
  Canvas.prototype.scroll = function(delta) {
    const node3 = this._viewport;
    let matrix = node3.getCTM();
    if (delta) {
      this._changeViewbox(function() {
        delta = assign({ dx: 0, dy: 0 }, delta || {});
        matrix = this._svg.createSVGMatrix().translate(delta.dx, delta.dy).multiply(matrix);
        setCTM(node3, matrix);
      });
    }
    return { x: matrix.e, y: matrix.f };
  };
  Canvas.prototype.scrollToElement = function(element, padding) {
    let defaultPadding = 100;
    const elements = this._resolveElements(element);
    if (!elements.length) {
      return;
    }
    const rootElement = this.findRoot(elements);
    if (!rootElement) {
      return;
    }
    if (rootElement !== this.getRootElement()) {
      this.setRootElement(rootElement);
    }
    const visibleElements = elements.filter((e2) => e2 != rootElement);
    if (!visibleElements.length) {
      return;
    }
    if (!padding) {
      padding = {};
    }
    if (typeof padding === "number") {
      defaultPadding = padding;
    }
    padding = {
      top: padding.top || defaultPadding,
      right: padding.right || defaultPadding,
      bottom: padding.bottom || defaultPadding,
      left: padding.left || defaultPadding
    };
    const elementBounds = getBBox(visibleElements), elementTrbl = asTRBL(elementBounds), viewboxBounds = this.viewbox(), zoom = this.zoom();
    let dx, dy;
    viewboxBounds.y += padding.top / zoom;
    viewboxBounds.x += padding.left / zoom;
    viewboxBounds.width -= (padding.right + padding.left) / zoom;
    viewboxBounds.height -= (padding.bottom + padding.top) / zoom;
    const viewboxTrbl = asTRBL(viewboxBounds);
    const canFit = elementBounds.width < viewboxBounds.width && elementBounds.height < viewboxBounds.height;
    if (!canFit) {
      dx = elementBounds.x - viewboxBounds.x;
      dy = elementBounds.y - viewboxBounds.y;
    } else {
      const dRight = Math.max(0, elementTrbl.right - viewboxTrbl.right), dLeft = Math.min(0, elementTrbl.left - viewboxTrbl.left), dBottom = Math.max(0, elementTrbl.bottom - viewboxTrbl.bottom), dTop = Math.min(0, elementTrbl.top - viewboxTrbl.top);
      dx = dRight || dLeft;
      dy = dBottom || dTop;
    }
    this.scroll({ dx: -dx * zoom, dy: -dy * zoom });
  };
  Canvas.prototype.zoom = function(newScale, center) {
    if (!newScale) {
      return this.viewbox(newScale).scale;
    }
    if (newScale === "fit-viewport") {
      return this._fitViewport(center);
    }
    let outer, matrix;
    this._changeViewbox(function() {
      if (typeof center !== "object") {
        outer = this.viewbox().outer;
        center = {
          x: outer.width / 2,
          y: outer.height / 2
        };
      }
      matrix = this._setZoom(newScale, center);
    });
    return round(matrix.a, 1e3);
  };
  function setCTM(node3, m) {
    const mstr = "matrix(" + m.a + "," + m.b + "," + m.c + "," + m.d + "," + m.e + "," + m.f + ")";
    node3.setAttribute("transform", mstr);
  }
  Canvas.prototype._fitViewport = function(center) {
    const vbox = this.viewbox(), outer = vbox.outer, inner = vbox.inner;
    let newScale, newViewbox;
    if (inner.x >= 0 && inner.y >= 0 && inner.x + inner.width <= outer.width && inner.y + inner.height <= outer.height && !center) {
      newViewbox = {
        x: 0,
        y: 0,
        width: Math.max(inner.width + inner.x, outer.width),
        height: Math.max(inner.height + inner.y, outer.height)
      };
    } else {
      newScale = Math.min(1, outer.width / inner.width, outer.height / inner.height);
      newViewbox = {
        x: inner.x + (center ? inner.width / 2 - outer.width / newScale / 2 : 0),
        y: inner.y + (center ? inner.height / 2 - outer.height / newScale / 2 : 0),
        width: outer.width / newScale,
        height: outer.height / newScale
      };
    }
    this.viewbox(newViewbox);
    return this.viewbox(false).scale;
  };
  Canvas.prototype._setZoom = function(scale, center) {
    const svg = this._svg, viewport = this._viewport;
    const matrix = svg.createSVGMatrix();
    const point = svg.createSVGPoint();
    let centerPoint, originalPoint, currentMatrix, scaleMatrix, newMatrix;
    currentMatrix = viewport.getCTM();
    const currentScale = currentMatrix.a;
    if (center) {
      centerPoint = assign(point, center);
      originalPoint = centerPoint.matrixTransform(currentMatrix.inverse());
      scaleMatrix = matrix.translate(originalPoint.x, originalPoint.y).scale(1 / currentScale * scale).translate(-originalPoint.x, -originalPoint.y);
      newMatrix = currentMatrix.multiply(scaleMatrix);
    } else {
      newMatrix = matrix.scale(scale);
    }
    setCTM(this._viewport, newMatrix);
    return newMatrix;
  };
  Canvas.prototype.getSize = function() {
    return {
      width: this._container.clientWidth,
      height: this._container.clientHeight
    };
  };
  Canvas.prototype.getAbsoluteBBox = function(element) {
    const vbox = this.viewbox();
    let bbox;
    if (element.waypoints) {
      const gfx = this.getGraphics(element);
      bbox = gfx.getBBox();
    } else {
      bbox = element;
    }
    const x = bbox.x * vbox.scale - vbox.x * vbox.scale;
    const y = bbox.y * vbox.scale - vbox.y * vbox.scale;
    const width = bbox.width * vbox.scale;
    const height = bbox.height * vbox.scale;
    return {
      x,
      y,
      width,
      height
    };
  };
  Canvas.prototype.resized = function() {
    delete this._cachedViewbox;
    this._eventBus.fire("canvas.resized");
  };

  // node_modules/diagram-js/lib/core/ElementRegistry.js
  var ELEMENT_ID = "data-element-id";
  function ElementRegistry(eventBus) {
    this._elements = {};
    this._eventBus = eventBus;
  }
  ElementRegistry.$inject = ["eventBus"];
  ElementRegistry.prototype.add = function(element, gfx, secondaryGfx) {
    var id = element.id;
    this._validateId(id);
    attr(gfx, ELEMENT_ID, id);
    if (secondaryGfx) {
      attr(secondaryGfx, ELEMENT_ID, id);
    }
    this._elements[id] = { element, gfx, secondaryGfx };
  };
  ElementRegistry.prototype.remove = function(element) {
    var elements = this._elements, id = element.id || element, container = id && elements[id];
    if (container) {
      attr(container.gfx, ELEMENT_ID, "");
      if (container.secondaryGfx) {
        attr(container.secondaryGfx, ELEMENT_ID, "");
      }
      delete elements[id];
    }
  };
  ElementRegistry.prototype.updateId = function(element, newId) {
    this._validateId(newId);
    if (typeof element === "string") {
      element = this.get(element);
    }
    this._eventBus.fire("element.updateId", {
      element,
      newId
    });
    var gfx = this.getGraphics(element), secondaryGfx = this.getGraphics(element, true);
    this.remove(element);
    element.id = newId;
    this.add(element, gfx, secondaryGfx);
  };
  ElementRegistry.prototype.updateGraphics = function(filter2, gfx, secondary) {
    var id = filter2.id || filter2;
    var container = this._elements[id];
    if (secondary) {
      container.secondaryGfx = gfx;
    } else {
      container.gfx = gfx;
    }
    if (gfx) {
      attr(gfx, ELEMENT_ID, id);
    }
    return gfx;
  };
  ElementRegistry.prototype.get = function(filter2) {
    var id;
    if (typeof filter2 === "string") {
      id = filter2;
    } else {
      id = filter2 && attr(filter2, ELEMENT_ID);
    }
    var container = this._elements[id];
    return container && container.element;
  };
  ElementRegistry.prototype.filter = function(fn) {
    var filtered = [];
    this.forEach(function(element, gfx) {
      if (fn(element, gfx)) {
        filtered.push(element);
      }
    });
    return filtered;
  };
  ElementRegistry.prototype.find = function(fn) {
    var map = this._elements, keys = Object.keys(map);
    for (var i = 0; i < keys.length; i++) {
      var id = keys[i], container = map[id], element = container.element, gfx = container.gfx;
      if (fn(element, gfx)) {
        return element;
      }
    }
  };
  ElementRegistry.prototype.getAll = function() {
    return this.filter(function(e2) {
      return e2;
    });
  };
  ElementRegistry.prototype.forEach = function(fn) {
    var map = this._elements;
    Object.keys(map).forEach(function(id) {
      var container = map[id], element = container.element, gfx = container.gfx;
      return fn(element, gfx);
    });
  };
  ElementRegistry.prototype.getGraphics = function(filter2, secondary) {
    var id = filter2.id || filter2;
    var container = this._elements[id];
    return container && (secondary ? container.secondaryGfx : container.gfx);
  };
  ElementRegistry.prototype._validateId = function(id) {
    if (!id) {
      throw new Error("element must have an id");
    }
    if (this._elements[id]) {
      throw new Error("element with id " + id + " already added");
    }
  };

  // node_modules/object-refs/dist/index.js
  function extend2(collection, refs, property, target) {
    var inverseProperty = property.inverse;
    Object.defineProperty(collection, "remove", {
      value: function(element) {
        var idx = this.indexOf(element);
        if (idx !== -1) {
          this.splice(idx, 1);
          refs.unset(element, inverseProperty, target);
        }
        return element;
      }
    });
    Object.defineProperty(collection, "contains", {
      value: function(element) {
        return this.indexOf(element) !== -1;
      }
    });
    Object.defineProperty(collection, "add", {
      value: function(element, idx) {
        var currentIdx = this.indexOf(element);
        if (typeof idx === "undefined") {
          if (currentIdx !== -1) {
            return;
          }
          idx = this.length;
        }
        if (currentIdx !== -1) {
          this.splice(currentIdx, 1);
        }
        this.splice(idx, 0, element);
        if (currentIdx === -1) {
          refs.set(element, inverseProperty, target);
        }
      }
    });
    Object.defineProperty(collection, "__refs_collection", {
      value: true
    });
    return collection;
  }
  function isExtended(collection) {
    return collection.__refs_collection === true;
  }
  function hasOwnProperty(e2, property) {
    return Object.prototype.hasOwnProperty.call(e2, property.name || property);
  }
  function defineCollectionProperty(ref, property, target) {
    var collection = extend2(target[property.name] || [], ref, property, target);
    Object.defineProperty(target, property.name, {
      enumerable: property.enumerable,
      value: collection
    });
    if (collection.length) {
      collection.forEach(function(o) {
        ref.set(o, property.inverse, target);
      });
    }
  }
  function defineProperty(ref, property, target) {
    var inverseProperty = property.inverse;
    var _value = target[property.name];
    Object.defineProperty(target, property.name, {
      configurable: property.configurable,
      enumerable: property.enumerable,
      get: function() {
        return _value;
      },
      set: function(value) {
        if (value === _value) {
          return;
        }
        var old = _value;
        _value = null;
        if (old) {
          ref.unset(old, inverseProperty, target);
        }
        _value = value;
        ref.set(_value, inverseProperty, target);
      }
    });
  }
  function Refs(a, b) {
    if (!(this instanceof Refs)) {
      return new Refs(a, b);
    }
    a.inverse = b;
    b.inverse = a;
    this.props = {};
    this.props[a.name] = a;
    this.props[b.name] = b;
  }
  Refs.prototype.bind = function(target, property) {
    if (typeof property === "string") {
      if (!this.props[property]) {
        throw new Error("no property <" + property + "> in ref");
      }
      property = this.props[property];
    }
    if (property.collection) {
      defineCollectionProperty(this, property, target);
    } else {
      defineProperty(this, property, target);
    }
  };
  Refs.prototype.ensureRefsCollection = function(target, property) {
    var collection = target[property.name];
    if (!isExtended(collection)) {
      defineCollectionProperty(this, property, target);
    }
    return collection;
  };
  Refs.prototype.ensureBound = function(target, property) {
    if (!hasOwnProperty(target, property)) {
      this.bind(target, property);
    }
  };
  Refs.prototype.unset = function(target, property, value) {
    if (target) {
      this.ensureBound(target, property);
      if (property.collection) {
        this.ensureRefsCollection(target, property).remove(value);
      } else {
        target[property.name] = void 0;
      }
    }
  };
  Refs.prototype.set = function(target, property, value) {
    if (target) {
      this.ensureBound(target, property);
      if (property.collection) {
        this.ensureRefsCollection(target, property).add(value);
      } else {
        target[property.name] = value;
      }
    }
  };

  // node_modules/diagram-js/lib/model/index.js
  var parentRefs = new Refs({ name: "children", enumerable: true, collection: true }, { name: "parent" });
  var labelRefs = new Refs({ name: "labels", enumerable: true, collection: true }, { name: "labelTarget" });
  var attacherRefs = new Refs({ name: "attachers", collection: true }, { name: "host" });
  var outgoingRefs = new Refs({ name: "outgoing", collection: true }, { name: "source" });
  var incomingRefs = new Refs({ name: "incoming", collection: true }, { name: "target" });
  function ElementImpl() {
    Object.defineProperty(this, "businessObject", {
      writable: true
    });
    Object.defineProperty(this, "label", {
      get: function() {
        return this.labels[0];
      },
      set: function(newLabel) {
        var label = this.label, labels = this.labels;
        if (!newLabel && label) {
          labels.remove(label);
        } else {
          labels.add(newLabel, 0);
        }
      }
    });
    parentRefs.bind(this, "parent");
    labelRefs.bind(this, "labels");
    outgoingRefs.bind(this, "outgoing");
    incomingRefs.bind(this, "incoming");
  }
  function ShapeImpl() {
    ElementImpl.call(this);
    parentRefs.bind(this, "children");
    attacherRefs.bind(this, "host");
    attacherRefs.bind(this, "attachers");
  }
  e(ShapeImpl, ElementImpl);
  function RootImpl() {
    ElementImpl.call(this);
    parentRefs.bind(this, "children");
  }
  e(RootImpl, ShapeImpl);
  function LabelImpl() {
    ShapeImpl.call(this);
    labelRefs.bind(this, "labelTarget");
  }
  e(LabelImpl, ShapeImpl);
  function ConnectionImpl() {
    ElementImpl.call(this);
    outgoingRefs.bind(this, "source");
    incomingRefs.bind(this, "target");
  }
  e(ConnectionImpl, ElementImpl);
  var types = {
    connection: ConnectionImpl,
    shape: ShapeImpl,
    label: LabelImpl,
    root: RootImpl
  };
  function create2(type, attrs) {
    var Type = types[type];
    if (!Type) {
      throw new Error("unknown type: <" + type + ">");
    }
    return assign(new Type(), attrs);
  }

  // node_modules/diagram-js/lib/core/ElementFactory.js
  function ElementFactory() {
    this._uid = 12;
  }
  ElementFactory.prototype.createRoot = function(attrs) {
    return this.create("root", attrs);
  };
  ElementFactory.prototype.createLabel = function(attrs) {
    return this.create("label", attrs);
  };
  ElementFactory.prototype.createShape = function(attrs) {
    return this.create("shape", attrs);
  };
  ElementFactory.prototype.createConnection = function(attrs) {
    return this.create("connection", attrs);
  };
  ElementFactory.prototype.create = function(type, attrs) {
    attrs = assign({}, attrs || {});
    if (!attrs.id) {
      attrs.id = type + "_" + this._uid++;
    }
    return create2(type, attrs);
  };

  // node_modules/diagram-js/lib/core/EventBus.js
  var FN_REF = "__fn";
  var DEFAULT_PRIORITY = 1e3;
  var slice = Array.prototype.slice;
  function EventBus() {
    this._listeners = {};
    this.on("diagram.destroy", 1, this._destroy, this);
  }
  EventBus.prototype.on = function(events, priority, callback, that) {
    events = isArray2(events) ? events : [events];
    if (isFunction(priority)) {
      that = callback;
      callback = priority;
      priority = DEFAULT_PRIORITY;
    }
    if (!isNumber(priority)) {
      throw new Error("priority must be a number");
    }
    var actualCallback = callback;
    if (that) {
      actualCallback = bind(callback, that);
      actualCallback[FN_REF] = callback[FN_REF] || callback;
    }
    var self = this;
    events.forEach(function(e2) {
      self._addListener(e2, {
        priority,
        callback: actualCallback,
        next: null
      });
    });
  };
  EventBus.prototype.once = function(events, priority, callback, that) {
    var self = this;
    if (isFunction(priority)) {
      that = callback;
      callback = priority;
      priority = DEFAULT_PRIORITY;
    }
    if (!isNumber(priority)) {
      throw new Error("priority must be a number");
    }
    function wrappedCallback() {
      wrappedCallback.__isTomb = true;
      var result = callback.apply(that, arguments);
      self.off(events, wrappedCallback);
      return result;
    }
    wrappedCallback[FN_REF] = callback;
    this.on(events, priority, wrappedCallback);
  };
  EventBus.prototype.off = function(events, callback) {
    events = isArray2(events) ? events : [events];
    var self = this;
    events.forEach(function(event) {
      self._removeListener(event, callback);
    });
  };
  EventBus.prototype.createEvent = function(data) {
    var event = new InternalEvent();
    event.init(data);
    return event;
  };
  EventBus.prototype.fire = function(type, data) {
    var event, firstListener, returnValue, args;
    args = slice.call(arguments);
    if (typeof type === "object") {
      data = type;
      type = data.type;
    }
    if (!type) {
      throw new Error("no event type specified");
    }
    firstListener = this._listeners[type];
    if (!firstListener) {
      return;
    }
    if (data instanceof InternalEvent) {
      event = data;
    } else {
      event = this.createEvent(data);
    }
    args[0] = event;
    var originalType = event.type;
    if (type !== originalType) {
      event.type = type;
    }
    try {
      returnValue = this._invokeListeners(event, args, firstListener);
    } finally {
      if (type !== originalType) {
        event.type = originalType;
      }
    }
    if (returnValue === void 0 && event.defaultPrevented) {
      returnValue = false;
    }
    return returnValue;
  };
  EventBus.prototype.handleError = function(error) {
    return this.fire("error", { error }) === false;
  };
  EventBus.prototype._destroy = function() {
    this._listeners = {};
  };
  EventBus.prototype._invokeListeners = function(event, args, listener) {
    var returnValue;
    while (listener) {
      if (event.cancelBubble) {
        break;
      }
      returnValue = this._invokeListener(event, args, listener);
      listener = listener.next;
    }
    return returnValue;
  };
  EventBus.prototype._invokeListener = function(event, args, listener) {
    var returnValue;
    if (listener.callback.__isTomb) {
      return returnValue;
    }
    try {
      returnValue = invokeFunction(listener.callback, args);
      if (returnValue !== void 0) {
        event.returnValue = returnValue;
        event.stopPropagation();
      }
      if (returnValue === false) {
        event.preventDefault();
      }
    } catch (error) {
      if (!this.handleError(error)) {
        console.error("unhandled error in event listener", error);
        throw error;
      }
    }
    return returnValue;
  };
  EventBus.prototype._addListener = function(event, newListener) {
    var listener = this._getListeners(event), previousListener;
    if (!listener) {
      this._setListeners(event, newListener);
      return;
    }
    while (listener) {
      if (listener.priority < newListener.priority) {
        newListener.next = listener;
        if (previousListener) {
          previousListener.next = newListener;
        } else {
          this._setListeners(event, newListener);
        }
        return;
      }
      previousListener = listener;
      listener = listener.next;
    }
    previousListener.next = newListener;
  };
  EventBus.prototype._getListeners = function(name) {
    return this._listeners[name];
  };
  EventBus.prototype._setListeners = function(name, listener) {
    this._listeners[name] = listener;
  };
  EventBus.prototype._removeListener = function(event, callback) {
    var listener = this._getListeners(event), nextListener, previousListener, listenerCallback;
    if (!callback) {
      this._setListeners(event, null);
      return;
    }
    while (listener) {
      nextListener = listener.next;
      listenerCallback = listener.callback;
      if (listenerCallback === callback || listenerCallback[FN_REF] === callback) {
        if (previousListener) {
          previousListener.next = nextListener;
        } else {
          this._setListeners(event, nextListener);
        }
      }
      previousListener = listener;
      listener = nextListener;
    }
  };
  function InternalEvent() {
  }
  InternalEvent.prototype.stopPropagation = function() {
    this.cancelBubble = true;
  };
  InternalEvent.prototype.preventDefault = function() {
    this.defaultPrevented = true;
  };
  InternalEvent.prototype.init = function(data) {
    assign(this, data || {});
  };
  function invokeFunction(fn, args) {
    return fn.apply(null, args);
  }

  // node_modules/diagram-js/lib/util/GraphicsUtil.js
  function getVisual(gfx) {
    return gfx.childNodes[0];
  }
  function getChildren(gfx) {
    return gfx.parentNode.childNodes[1];
  }

  // node_modules/diagram-js/lib/util/SvgTransformUtil.js
  function translate(gfx, x, y) {
    var translate2 = createTransform();
    translate2.setTranslate(x, y);
    transform(gfx, translate2);
  }

  // node_modules/diagram-js/lib/core/GraphicsFactory.js
  function GraphicsFactory(eventBus, elementRegistry) {
    this._eventBus = eventBus;
    this._elementRegistry = elementRegistry;
  }
  GraphicsFactory.$inject = ["eventBus", "elementRegistry"];
  GraphicsFactory.prototype._getChildrenContainer = function(element) {
    var gfx = this._elementRegistry.getGraphics(element);
    var childrenGfx;
    if (!element.parent) {
      childrenGfx = gfx;
    } else {
      childrenGfx = getChildren(gfx);
      if (!childrenGfx) {
        childrenGfx = create("g");
        classes(childrenGfx).add("djs-children");
        append(gfx.parentNode, childrenGfx);
      }
    }
    return childrenGfx;
  };
  GraphicsFactory.prototype._clear = function(gfx) {
    var visual = getVisual(gfx);
    clear(visual);
    return visual;
  };
  GraphicsFactory.prototype._createContainer = function(type, childrenGfx, parentIndex, isFrame) {
    var outerGfx = create("g");
    classes(outerGfx).add("djs-group");
    if (typeof parentIndex !== "undefined") {
      prependTo(outerGfx, childrenGfx, childrenGfx.childNodes[parentIndex]);
    } else {
      append(childrenGfx, outerGfx);
    }
    var gfx = create("g");
    classes(gfx).add("djs-element");
    classes(gfx).add("djs-" + type);
    if (isFrame) {
      classes(gfx).add("djs-frame");
    }
    append(outerGfx, gfx);
    var visual = create("g");
    classes(visual).add("djs-visual");
    append(gfx, visual);
    return gfx;
  };
  GraphicsFactory.prototype.create = function(type, element, parentIndex) {
    var childrenGfx = this._getChildrenContainer(element.parent);
    return this._createContainer(type, childrenGfx, parentIndex, isFrameElement(element));
  };
  GraphicsFactory.prototype.updateContainments = function(elements) {
    var self = this, elementRegistry = this._elementRegistry, parents;
    parents = reduce(elements, function(map, e2) {
      if (e2.parent) {
        map[e2.parent.id] = e2.parent;
      }
      return map;
    }, {});
    forEach(parents, function(parent) {
      var children = parent.children;
      if (!children) {
        return;
      }
      var childrenGfx = self._getChildrenContainer(parent);
      var expected = childrenGfx.firstChild;
      forEach(children, function(child) {
        var childGfx = elementRegistry.getGraphics(child).parentNode;
        if (childGfx === expected) {
          expected = expected.nextSibling;
        } else {
          childrenGfx.insertBefore(childGfx, expected);
        }
      });
    });
  };
  GraphicsFactory.prototype.drawShape = function(visual, element, attrs = {}) {
    var eventBus = this._eventBus;
    return eventBus.fire("render.shape", { gfx: visual, element, attrs });
  };
  GraphicsFactory.prototype.getShapePath = function(element) {
    var eventBus = this._eventBus;
    return eventBus.fire("render.getShapePath", element);
  };
  GraphicsFactory.prototype.drawConnection = function(visual, element, attrs = {}) {
    var eventBus = this._eventBus;
    return eventBus.fire("render.connection", { gfx: visual, element, attrs });
  };
  GraphicsFactory.prototype.getConnectionPath = function(connection) {
    var eventBus = this._eventBus;
    return eventBus.fire("render.getConnectionPath", connection);
  };
  GraphicsFactory.prototype.update = function(type, element, gfx) {
    if (!element.parent) {
      return;
    }
    var visual = this._clear(gfx);
    if (type === "shape") {
      this.drawShape(visual, element);
      translate(gfx, element.x, element.y);
    } else if (type === "connection") {
      this.drawConnection(visual, element);
    } else {
      throw new Error("unknown type: " + type);
    }
    if (element.hidden) {
      attr(gfx, "display", "none");
    } else {
      attr(gfx, "display", "block");
    }
  };
  GraphicsFactory.prototype.remove = function(element) {
    var gfx = this._elementRegistry.getGraphics(element);
    remove(gfx.parentNode);
  };
  function prependTo(newNode, parentNode, siblingNode) {
    var node3 = siblingNode || parentNode.firstChild;
    if (newNode === node3) {
      return;
    }
    parentNode.insertBefore(newNode, node3);
  }

  // node_modules/diagram-js/lib/core/index.js
  var core_default = {
    __depends__: [draw_default],
    __init__: ["canvas"],
    canvas: ["type", Canvas],
    elementRegistry: ["type", ElementRegistry],
    elementFactory: ["type", ElementFactory],
    eventBus: ["type", EventBus],
    graphicsFactory: ["type", GraphicsFactory]
  };

  // node_modules/diagram-js/lib/Diagram.js
  function bootstrap(modules) {
    var injector = new Injector(modules);
    injector.init();
    return injector;
  }
  function createInjector(options) {
    options = options || {};
    var configModule = {
      "config": ["value", options]
    };
    var modules = [configModule, core_default].concat(options.modules || []);
    return bootstrap(modules);
  }
  function Diagram(options, injector) {
    this._injector = injector || createInjector(options);
    this.get("eventBus").fire("diagram.init");
  }
  Diagram.prototype.get = function(name, strict) {
    return this._injector.get(name, strict);
  };
  Diagram.prototype.invoke = function(func, context, locals) {
    return this._injector.invoke(func, context, locals);
  };
  Diagram.prototype.destroy = function() {
    this.get("eventBus").fire("diagram.destroy");
  };
  Diagram.prototype.clear = function() {
    this.get("eventBus").fire("diagram.clear");
  };

  // main.js
  function add2(parent, child) {
    parent.appendChild(child);
    return child;
  }
  var W = 1680;
  var H = 1060;
  var diagram = new Diagram({
    canvas: { container: document.querySelector("#canvas"), width: W, height: H }
  });
  var canvas = diagram.get("canvas");
  var root = canvas.getContainer().querySelector("svg");
  var C = {
    ink: "#3b4a5a",
    sub: "#5a6a7a",
    line: "#465561",
    green: "#1a7f37",
    orange: "#c26200",
    gray: "#8a939e",
    node: "#ffffff",
    nodeStroke: "#5b6b7b"
  };
  var defs = add2(root, create("defs"));
  function marker(id, color) {
    const m = add2(defs, create("marker", {
      id,
      viewBox: "0 0 12 12",
      refX: 11,
      refY: 6,
      markerWidth: 9,
      markerHeight: 9,
      orient: "auto-start-reverse"
    }));
    add2(m, create("path", { d: "M1,1 L11,6 L1,11 Z", fill: color }));
  }
  marker("arw", C.line);
  marker("arwG", C.green);
  marker("arwO", C.orange);
  marker("arwX", C.gray);
  function text(parent, str, x, y, { size = 12, weight = "normal", color = C.ink, anchor = "start", spacing = 14 } = {}) {
    const t = add2(parent, create("text", {
      x,
      y,
      "font-size": size,
      "font-weight": weight,
      fill: color,
      "text-anchor": anchor
    }));
    String(str).split("\n").forEach((line, i) => {
      add2(t, create("tspan", { x, dy: i === 0 ? 0 : spacing })).textContent = line;
    });
    return t;
  }
  function wrap(str, chars) {
    const out = [];
    let cur = "";
    str.split(/\s+/).forEach((w) => {
      if ((cur + " " + w).trim().length > chars) {
        if (cur) out.push(cur);
        cur = w;
      } else cur = (cur + " " + w).trim();
    });
    if (cur) out.push(cur);
    return out.join("\n");
  }
  var layers = {
    panels: canvas.getLayer("panels", 5),
    conn: canvas.getLayer("connections", 10),
    nodes: canvas.getLayer("nodes", 20),
    cards: canvas.getLayer("cards", 30),
    labels: canvas.getLayer("labels", 40)
  };
  function panel(name, role, x, y, w, h, fill, stroke) {
    const g = add2(layers.panels, create("g"));
    add2(g, create("rect", { x, y, width: w, height: h, rx: 12, fill, stroke, "stroke-width": 1.4, "stroke-dasharray": "6 4", opacity: 0.9 }));
    text(g, name.toUpperCase(), x + 14, y + 24, { size: 14, weight: "bold", color: stroke });
    text(g, role, x + 14, y + 42, { size: 11, color: C.sub });
    return g;
  }
  function node2(x, y, w, h, title, sub, shape = "rect") {
    const g = add2(layers.nodes, create("g"));
    if (shape === "hex") {
      add2(g, create("polygon", {
        points: [[x, y + h / 2], [x + w * 0.18, y], [x + w * 0.82, y], [x + w, y + h / 2], [x + w * 0.82, y + h], [x + w * 0.18, y + h]].map((p) => p.join(",")).join(" "),
        fill: C.node,
        stroke: C.nodeStroke,
        "stroke-width": 1.4
      }));
    } else if (shape === "db") {
      add2(g, create("path", {
        d: `M${x},${y + 8} A${w / 2},8 0 0 1 ${x + w},${y + 8} L${x + w},${y + h - 8} A${w / 2},8 0 0 1 ${x},${y + h - 8} Z M${x},${y + 8} A${w / 2},8 0 0 0 ${x + w},${y + 8}`,
        fill: C.node,
        stroke: C.nodeStroke,
        "stroke-width": 1.4
      }));
    } else {
      add2(g, create("rect", { x, y, width: w, height: h, rx: 7, fill: C.node, stroke: C.nodeStroke, "stroke-width": 1.4 }));
    }
    const cy = y + (sub ? h / 2 - 4 : h / 2);
    text(g, title, x + w / 2, cy + 4, { size: 11.5, weight: "bold", anchor: "middle" });
    if (sub) text(g, sub, x + w / 2, cy + 18, { size: 9.5, color: C.sub, anchor: "middle", spacing: 11 });
    return { x, y, w, h, g };
  }
  function card(x, y, w, items, { size = 10 } = {}) {
    const lines = [];
    items.forEach(([head, bullets]) => {
      if (head) lines.push({ t: head, bold: true });
      bullets.forEach((b) => {
        const wrapped = wrap("\u2022 " + b, Math.floor((w - 18) / (size * 0.54)));
        wrapped.split("\n").forEach((l, i) => lines.push({ t: l, bold: false, cont: i > 0 }));
      });
    });
    const h = 10 + lines.length * 13.6 + 4;
    const g = add2(layers.cards, create("g"));
    add2(g, create("rect", { x, y, width: w, height: h, rx: 8, fill: "#ffffff", stroke: "#b9c2cb", "stroke-width": 1, "stroke-dasharray": "2 3" }));
    let cy = y + 19;
    lines.forEach((l) => {
      text(g, l.t, x + 9, cy, { size: l.bold ? size + 1 : size, weight: l.bold ? "bold" : "normal", color: l.bold ? C.ink : l.cont ? "#4a5560" : "#33414e" });
      cy += 13.6;
    });
    return { h };
  }
  function edge(pts, { color = C.line, width = 1.6, dash = null, markerId = "arw", label = null, labelX, labelY } = {}) {
    const a = { stroke: color, "stroke-width": width, fill: "none" };
    if (dash) a["stroke-dasharray"] = dash;
    const p = add2(layers.conn, createLine(pts, a, 8));
    p.setAttribute("marker-end", `url(#${markerId})`);
    if (label) {
      const t = add2(layers.labels, create("text", {
        x: labelX,
        y: labelY,
        "font-size": 10,
        "font-weight": "bold",
        fill: color,
        stroke: "#ffffff",
        "stroke-width": 3,
        "paint-order": "stroke"
      }));
      t.textContent = label;
    }
  }
  var mid = (n) => ({ x: n.x + n.w / 2, y: n.y + n.h / 2 });
  text(layers.labels, "HAL \u2014 Sistema nervoso", 24, 44, { size: 22, weight: "bold" });
  text(layers.labels, "ridisegnato con diagram-js (bpmn-io): Canvas + layer SVG, path smussati, marker \u2014 niente Mermaid", 24, 68, { size: 12.5, color: C.sub });
  function pill(x, y, w, h, t1, t2) {
    const g = add2(layers.nodes, create("g"));
    add2(g, create("rect", { x, y, width: w, height: h, rx: h / 2, fill: "#eef2f5", stroke: C.nodeStroke, "stroke-width": 1.6 }));
    text(g, t1, x + w / 2, y + h / 2 + (t2 ? -2 : 4), { size: 12, weight: "bold", anchor: "middle" });
    if (t2) text(g, t2, x + w / 2, y + h / 2 + 14, { size: 9, color: C.sub, anchor: "middle" });
    return { x, y, w, h, g };
  }
  var STIM = pill(24, 470, 120, 56, "STIMOLO", "Zed \xB7 MCP \xB7 CLI");
  var RISP = pill(700, 748, 160, 42, "RISPOSTA", null);
  panel("Riflesso \xB7 System 1 (Laya)", "hal_system1 \u2014 router.py, /systemone", 170, 120, 330, 650, "#f9dce6", "#c27ba0");
  var PF = node2(194, 196, 282, 64, "preflight TaskContract", "atomico <400ch \u2192 skip remoto");
  var NO = node2(194, 286, 282, 64, "noul triage / pre-filtro", "~2 ms \xB7 reuse 93,7%");
  var GA = node2(194, 376, 282, 72, "\u25C7 laya_gate: decide a margine", "mai a confidence \xB7 k\u22654 solo ranking");
  card(194, 480, 282, [
    ["Cosa fa", [
      "smista ogni richiesta senza ragionare",
      "noul \u2192 routing / choice / score",
      "margine \u22650,5 diretto; <0,15 escalation"
    ]],
    ["Vantaggi", [
      "~2 ms, reuse 93,7% su ~56k chiamate",
      "non paga il costo S2 se il caso \xE8 chiuso",
      "soglie tarate dalla telemetria"
    ]]
  ]);
  panel("Tronco encefalico \xB7 Gateway core", "hal_gateway \u2014 gateway_core.py", 530, 90, 520, 640, "#d8efe2", "#3f8f5f");
  var SID = node2(556, 166, 300, 56, "session_id deterministico", "api_key + workspace + conversation");
  var CAC = node2(556, 238, 300, 56, "Cache L1 Redis \u2014 SHA-256", "mielinizzazione: mai ripagare");
  var BRK = node2(556, 310, 300, 76, "\u25C7 Circuit breaker", "probe half-open \u2192 fallback provider");
  var CTX = node2(556, 402, 300, 56, "context_manager", "compaction \xB7 filtro attentivo");
  var RED = node2(556, 474, 300, 56, "Retention & Redaction", "secret/PII \u2192 placeholder ({{secret}})");
  card(556, 560, 300, [
    ["Cosa fa", [
      "identit\xE0, cache, breaker, contesto, redazione"
    ]],
    ["Vantaggi", [
      "contenuti identici mai ripagati",
      "provider in guasto degrada, non crolla",
      "veleni (secret/PII) mai nei log",
      "finestra sempre sotto soglia"
    ]]
  ]);
  panel("Corteccia \xB7 System 2", "hal_system2 \u2014 runner + evaluation", 1080, 90, 570, 410, "#fdeccd", "#c26200");
  var POL = node2(1104, 150, 240, 56, "SystemTwoEngine", "EXTERNAL_MODE=0 \u2192 ACTIVE_MODEL");
  var SSE = node2(1104, 222, 240, 56, "streaming SSE", "ToolCallAccumulator");
  var EVA = node2(1104, 294, 240, 56, "EvaluationEngine", "replay \xB7 shadow \xB7 rollback");
  var SPE = node2(1372, 150, 262, 120, "Urgency / Speculativo", "doc 16+23:\nbozza subito, corregge\nsolo se disaccordo (~33 ms)");
  card(1104, 368, 530, [
    ["Cosa fa", ["pianificazione, codice, refactoring; valutazione con replay/shadow; sotto deadline serve la bozza (16/23)"]],
    ["Vantaggi", ["profondit\xE0 solo dove serve \xB7 gate rollback prima del cambio \xB7 latenza percepita dimezzata sui bucket concordi"]]
  ], { size: 9.5 });
  panel("Ippocampo \xB7 Toth v0", "toth_index.py \u2192 toth-index.json", 1080, 550, 570, 220, "#dcefdc", "#3f7a3f");
  var TIX = node2(1104, 596, 160, 52, "toth_index.py", "gemello del canone");
  var TJS = node2(1284, 596, 150, 52, "toth-index.json", "byte-deterministico", "db");
  var TGA = node2(1454, 596, 180, 52, "\u2B21 gate CI", "check-toth-index --check", "hex");
  card(1104, 664, 510, [
    ["Cosa fa", ["indicizza il canone (33+ voci), marca il drift \u2014 registra, non decide"]],
    ["Vantaggi", ["zero traffico \xB7 freshness come gate CI \xB7 fonti assenti subito (present:false)"]]
  ], { size: 9.5 });
  panel("Periferia \xB7 agenti & consumer", "a-agentzero \u2192 L1 \u2192 L2 di progetto", 530, 795, 520, 245, "#d7f0f7", "#2f7d93");
  var A0 = node2(556, 852, 200, 52, "a-agentzero", "L0 protocollo");
  var L1N = node2(556, 920, 200, 52, "9 agenti L1", "a-harness, a-product\u2026");
  var L2N = node2(778, 852, 256, 52, "L2 \xB7 consumer hal_*", "fence hal-contract \xB7 MCP on-demand");
  card(778, 920, 256, [
    ["Cosa fa", ["porta il canone nei progetti reali"]],
    ["Vantaggi", ["fonte unica, zero duplicazioni", "monta solo ci\xF2 che serve"]]
  ], { size: 9.5 });
  panel("Propriocettori \xB7 telemetria & plasticit\xE0", "events/ \xB7 inbox/laya-outcomes \xB7 DB", 1080, 795, 570, 245, "#e5e2f4", "#5d4fa0");
  var RH = node2(1104, 848, 176, 52, "request_hash", "ecoato da ogni risposta");
  var VOT = node2(1104, 918, 176, 52, "auto_vote", "verit\xE0: diff HEAD/commit");
  var CUR = node2(1300, 918, 156, 52, "curva margin\u2192acc", "HT-011 \u2192 soglie");
  var TBs = node2(1470, 848, 160, 52, "token-budget.jsonl", "S1:S2 \u2265 3:1", "db");
  var DBs = node2(1470, 918, 160, 52, "router_calls", "tdd_requests", "db");
  edge([{ x: 144, y: 498 }, { x: 160, y: 498 }, { x: 160, y: 228 }, { x: 194, y: 228 }]);
  edge([mid(PF), { x: 335, y: 286 }]);
  edge([mid(NO), { x: 335, y: 376 }]);
  edge(
    [{ x: 194, y: 412 }, { x: 152, y: 412 }, { x: 152, y: 768 }, { x: 700, y: 768 }],
    { color: C.green, markerId: "arwG", width: 2, label: "margin \u2265 0,5 \xB7 k<4 \u2192 direct", labelX: 170, labelY: 762 }
  );
  edge(
    [{ x: 476, y: 400 }, { x: 520, y: 400 }, { x: 520, y: 194 }, { x: 556, y: 194 }],
    { color: C.orange, markerId: "arwO", width: 2, label: "escalate", labelX: 490, labelY: 388 }
  );
  edge([mid(SID), { x: 706, y: 238 }]);
  edge([mid(CAC), { x: 706, y: 310 }]);
  edge([mid(BRK), { x: 706, y: 402 }]);
  edge([mid(CTX), { x: 706, y: 474 }]);
  edge(
    [{ x: 856, y: 348 }, { x: 870, y: 348 }, { x: 870, y: 142 }, { x: 1224, y: 142 }, { x: 1224, y: 150 }],
    { label: "provider", labelX: 960, labelY: 136 }
  );
  edge([mid(POL), { x: 1224, y: 222 }]);
  edge([mid(SSE), { x: 1224, y: 294 }]);
  edge([{ x: 1104, y: 322 }, { x: 1062, y: 322 }, { x: 1062, y: 430 }, { x: 856, y: 430 }]);
  edge([{ x: 706, y: 530 }, { x: 706, y: 748 }]);
  edge(
    [{ x: 1503, y: 270 }, { x: 1662, y: 270 }, { x: 1662, y: 755 }, { x: 860, y: 755 }],
    { color: C.gray, dash: "5 5", markerId: "arwX", label: "bozza + correzione", labelX: 1150, labelY: 741 }
  );
  edge([{ x: 780, y: 790 }, { x: 780, y: 806 }, { x: 656, y: 806 }, { x: 656, y: 840 }]);
  edge([{ x: 860, y: 769 }, { x: 940, y: 769 }, { x: 940, y: 830 }, { x: 1104, y: 830 }, { x: 1104, y: 848 }]);
  edge([mid(A0), { x: 656, y: 920 }]);
  edge([{ x: 756, y: 946 }, { x: 830, y: 946 }, { x: 830, y: 904 }]);
  edge([mid(RH), { x: 1192, y: 918 }]);
  edge([{ x: 1280, y: 944 }, { x: 1300, y: 944 }]);
  edge(
    [{ x: 706, y: 530 }, { x: 870, y: 530 }, { x: 870, y: 512 }, { x: 1062, y: 512 }, { x: 1062, y: 1046 }, { x: 1550, y: 1046 }, { x: 1550, y: 970 }],
    { color: C.gray, dash: "5 5", markerId: "arwX", label: "scritture redatte", labelX: 900, labelY: 526 }
  );
  edge(
    [{ x: 1378, y: 970 }, { x: 1378, y: 1052 }, { x: 508, y: 1052 }, { x: 508, y: 448 }, { x: 476, y: 448 }],
    { color: C.green, dash: "8 4", markerId: "arwG", width: 2.4, label: "ricalibra le soglie (voto = verit\xE0 esterna)", labelX: 640, labelY: 1046 }
  );
  edge(
    [{ x: 1034, y: 878 }, { x: 1068, y: 878 }, { x: 1068, y: 622 }, { x: 1104, y: 622 }],
    { color: C.gray, dash: "5 5", markerId: "arwX", label: "rigenera indice", labelX: 1040, labelY: 892 }
  );
  edge(
    [{ x: 1544, y: 648 }, { x: 1544, y: 672 }, { x: 1662, y: 672 }, { x: 1662, y: 1040 }, { x: 520, y: 1040 }, { x: 520, y: 946 }, { x: 556, y: 946 }],
    { color: C.gray, dash: "5 5", markerId: "arwX", label: "registra, non decide", labelX: 1180, labelY: 1034 }
  );
})();
