const API = 'http://localhost:8000';
const { createApp, ref, computed, nextTick, onUnmounted } = Vue;

createApp({
  setup() {
    const tab = ref('dashboard');
    const loading = ref(false);
    const fixing = ref(false);
    const error = ref('');
    const data = ref({});
    const processes = ref([]);
    const startupItems = ref([]);
    const fixScript = ref('');
    const procFilter = ref('');
    const scanTime = ref('');
    const chartInstances = {};
    let autoTimer = null;

    const tabs = [
      { id: 'dashboard', icon: '📊', label: '仪表盘' },
      { id: 'processes', icon: '📋', label: '进程' },
      { id: 'startup', icon: '🚀', label: '启动项' },
      { id: 'report', icon: '📄', label: '报告' },
    ];

    const filteredProcs = computed(() => {
      const q = procFilter.value.toLowerCase();
      return q ? processes.value.filter(p => p.name.toLowerCase().includes(q)) : processes.value;
    });

    const scorePct = computed(() => data.value.score ?? 80);
    const scoreColor = computed(() => {
      const s = data.value.score ?? 80;
      return s >= 80 ? '#22c55e' : s >= 60 ? '#eab308' : s >= 40 ? '#f97316' : '#ef4444';
    });
    const scoreLevel = computed(() => data.value.level ?? '--');

    const dimCards = computed(() => {
      const dims = data.value.dimensions ?? {};
      const map = [
        { key:'memory', name:'内存', icon:'🧠', unit:'%' },
        { key:'cpu', name:'CPU', icon:'⚡', unit:'%' },
        { key:'disk_space', name:'磁盘空间', icon:'💾', unit:'GB' },
        { key:'disk_io', name:'磁盘IO', icon:'🔃', unit:'' },
        { key:'bloat', name:'流氓进程', icon:'☠️', unit:'个' },
        { key:'startup', name:'启动项', icon:'🚀', unit:'个' },
      ];
      return map.map(m => {
        const d = dims[m.key] || {};
        const s = d.score ?? 100;
        return {
          ...m,
          val: d.value ?? 0,
          pct: s,
          detail: d.detail ?? '--',
          color: s >= 80 ? '#22c55e' : s >= 60 ? '#eab308' : '#ef4444',
        };
      });
    });

    async function apiGet(path) {
      const r = await fetch(API + path, { signal: AbortSignal.timeout(15000) });
      if (!r.ok) throw new Error(`${r.status}`);
      return r.json();
    }

    async function doScan() {
      loading.value = true; error.value = '';
      try {
        const [a, r, p, s] = await Promise.all([
          apiGet('/api/analyze'),
          apiGet('/api/recommendations'),
          apiGet('/api/processes'),
          apiGet('/api/startup'),
        ]);
        data.value = { ...a, recs: r.recommendations };
        processes.value = p.processes ?? [];
        startupItems.value = s.startup_items ?? [];
        scanTime.value = new Date().toLocaleTimeString('zh-CN');
        await nextTick();
        setTimeout(initCharts, 50);
      } catch (e) {
        if (e.name !== 'AbortError') error.value = '扫描失败: ' + e.message;
      } finally { loading.value = false; }
    }

    async function genFix() {
      fixing.value = true;
      try {
        const r = await fetch(API + '/api/generate-fix', {
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: 'fix_type=all'
        });
        fixScript.value = (await r.json()).script;
      } catch (e) { error.value = '生成失败: ' + e.message; }
      finally { fixing.value = false; }
    }

    async function copyFix() {
      try { await navigator.clipboard.writeText(fixScript.value); error.value = '已复制到剪贴板'; setTimeout(()=>error.value='',2000); }
      catch { error.value = '复制失败'; }
    }

    function initCharts() {
      // 1. CPU & 内存占比 — 双柱状图
      const dims = data.value.dimensions || {};
      const cpuPct = dims.cpu?.value ?? 0;
      const memPct = dims.memory?.value ?? 0;
      const diskPct = dims.disk_space?.value ?? 0;
      const ioVal = dims.disk_io?.value ?? 0;

      initChart('chart-cpu-mem', {
        tooltip: { trigger: 'axis' },
        grid: { top: 20, bottom: 20, left: 50, right: 20, containLabel: true },
        xAxis: { type: 'category', data: ['CPU 使用率', '内存使用率', '磁盘占用率', '磁盘队列'], axisLabel: { color: '#94a3b8', fontSize: 11 } },
        yAxis: { type: 'value', max: 100, axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: 'rgba(148,163,184,0.08)' } } },
        series: [{
          type: 'bar', barWidth: '40%',
          data: [
            { value: Math.round(cpuPct || 0), itemStyle: { color: cpuPct > 80 ? '#ef4444' : cpuPct > 50 ? '#eab308' : '#22c55e', borderRadius: [6,6,0,0] } },
            { value: Math.round(memPct || 0), itemStyle: { color: memPct > 80 ? '#ef4444' : memPct > 50 ? '#eab308' : '#22c55e', borderRadius: [6,6,0,0] } },
            { value: Math.round(diskPct || 0), itemStyle: { color: diskPct > 90 ? '#ef4444' : diskPct > 70 ? '#eab308' : '#22c55e', borderRadius: [6,6,0,0] } },
            { value: Math.min(ioVal * 25, 100), itemStyle: { color: ioVal > 2 ? '#ef4444' : '#22c55e', borderRadius: [6,6,0,0] } },
          ],
          label: { show: true, position: 'top', color: '#94a3b8', fontSize: 12, formatter: (p) => p.name === '磁盘队列' ? ioVal.toFixed(1) : p.value + '%' },
        }],
      });

      // 2. Top 10 进程
      const top10 = processes.value.slice(0, 10).reverse();
      initChart('chart-top10', {
        tooltip: { trigger: 'axis', formatter: (p) => `${p[0].name}<br/>内存: ${p[0].value} MB` },
        grid: { top: 10, bottom: 10, left: 90, right: 20 },
        xAxis: { type: 'value', axisLabel: { color: '#94a3b8' }, splitLine: { lineStyle: { color: 'rgba(148,163,184,0.06)' } } },
        yAxis: { type: 'category', data: top10.map(p => p.name).reverse(), axisLabel: { color: '#cbd5e1', fontSize: 10 } },
        series: [{
          type: 'bar', barWidth: 12,
          data: top10.map(p => ({
            value: Math.round(p.mem_mb),
            itemStyle: {
              color: p.is_bloat ? '#ef4444' : new echarts.graphic.LinearGradient(0,0,1,0, [
                { offset:0, color: '#6366f1' }, { offset:1, color: '#8b5cf6' }
              ]),
              borderRadius: [0, 6, 6, 0],
            }
          })),
        }],
      });

      // 3. 雷达图
      const radarDims = dims;
      initChart('chart-radar', {
        radar: {
          indicator: [
            { name: '内存', max: 100 }, { name: 'CPU', max: 100 },
            { name: '磁盘', max: 100 }, { name: 'IO', max: 100 },
            { name: '流氓', max: 100 }, { name: '启动', max: 100 },
          ],
          radius: '60%',
          shape: 'circle',
          axisName: { color: '#94a3b8', fontSize: 10 },
          splitArea: { areaStyle: { color: ['rgba(99,102,241,0.02)','rgba(99,102,241,0.04)','rgba(99,102,241,0.06)'] } },
          splitLine: { lineStyle: { color: 'rgba(99,102,241,0.1)' } },
          axisLine: { lineStyle: { color: 'rgba(99,102,241,0.15)' } },
        },
        series: [{
          type: 'radar',
          data: [{
            value: [
              radarDims.memory?.score ?? 100,
              radarDims.cpu?.score ?? 100,
              radarDims.disk_space?.score ?? 100,
              radarDims.disk_io?.score ?? 100,
              radarDims.bloat?.score ?? 100,
              radarDims.startup?.score ?? 100,
            ],
            areaStyle: { color: 'rgba(99,102,241,0.15)' },
            lineStyle: { color: '#6366f1', width: 2 },
            itemStyle: { color: '#6366f1' },
          }],
        }],
      });

      // 4. C盘空间饼图 — value=free_gb
      const freeGb = data.value.dimensions?.disk_space?.value ?? 0;
      const totalGb = 300;
      const usedGb = Math.round((totalGb - freeGb) * 10) / 10;
      const freeGbR = Math.round(freeGb * 10) / 10;
      initChart('chart-disk', {
        tooltip: { trigger: 'item', formatter: '{b}: {c}GB ({d}%)' },
        series: [{
          type: 'pie', radius: ['45%', '70%'], center: ['50%', '55%'],
          label: { color: '#94a3b8', fontSize: 11 },
          data: [
            { value: usedGb, name: '已使用', itemStyle: { color: '#f97316' } },
            { value: freeGbR, name: '空闲', itemStyle: { color: '#22c55e' } },
          ],
        }],
      });

      // 5. 流氓进程
      const bloatCount = dims.bloat?.value ?? 0;
      const safeCount = processes.value.length - bloatCount;
      initChart('chart-bloat', {
        tooltip: { trigger: 'item', formatter: '{b}: {c} 个' },
        series: [{
          type: 'pie', radius: ['45%', '70%'], center: ['50%', '55%'],
          label: { color: '#94a3b8', fontSize: 11 },
          data: [
            { value: bloatCount, name: '流氓进程', itemStyle: { color: '#ef4444' } },
            { value: Math.max(safeCount, 1), name: '正常进程', itemStyle: { color: '#22c55e' } },
          ],
        }],
      });
    }

    function initChart(id, option) {
      const el = document.getElementById(id);
      if (!el) return;
      if (!chartInstances[id]) {
        chartInstances[id] = echarts.init(el);
        window.addEventListener('resize', () => chartInstances[id]?.resize());
      }
      chartInstances[id].setOption(option, true);
    }

    function onTabSwitch() {
      nextTick(() => setTimeout(initCharts, 100));
    }

    autoTimer = setInterval(() => { if (!loading.value) doScan(); }, 30000);
    onUnmounted(() => clearInterval(autoTimer));

    setTimeout(doScan, 300);

    return {
      tab, loading, fixing, error, data, processes, startupItems, fixScript, procFilter,
      scanTime, tabs, filteredProcs, scorePct, scoreColor, scoreLevel, dimCards,
      doScan, genFix, copyFix, onTabSwitch,
    };
  }
}).mount('#app');
