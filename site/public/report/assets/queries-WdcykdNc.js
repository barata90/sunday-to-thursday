function e(e){return e.source.format===`derived`||e.source.format===`calendar`}function t(e){return e===`integer`||e===`decimal`}function n(e){return e===`date`||e===`datetime`}function r(e){let t=e.toUpperCase();return/^(TINYINT|SMALLINT|INTEGER|INT|BIGINT|HUGEINT|UTINYINT|USMALLINT|UINTEGER|UBIGINT|UHUGEINT|INT\d+)$/.test(t)?`integer`:/^(FLOAT|REAL|DOUBLE|FLOAT\d|DECIMAL|NUMERIC)/.test(t)?`decimal`:/^(VARCHAR|TEXT|STRING|CHAR|BPCHAR|UUID|ENUM)/.test(t)?`text`:t===`BOOLEAN`||t===`BOOL`?`boolean`:t===`DATE`?`date`:t.startsWith(`TIMESTAMP`)||t===`DATETIME`?`datetime`:t.startsWith(`TIME`)?`time`:`other`}function i(e){switch(e){case`integer`:return`BIGINT`;case`decimal`:return`DOUBLE`;case`text`:return`VARCHAR`;case`boolean`:return`BOOLEAN`;case`date`:return`DATE`;case`datetime`:return`TIMESTAMP`;case`time`:return`TIME`;default:return`VARCHAR`}}function a(e){return`"${e.replace(/"/g,`""`)}"`}function o(e){return`'${e.replace(/'/g,`''`)}'`}function s(e){return Number.isNaN(e)?`CAST('NaN' AS DOUBLE)`:e===1/0?`CAST('Infinity' AS DOUBLE)`:e===-1/0?`CAST('-Infinity' AS DOUBLE)`:Number.isInteger(e)&&Math.abs(e)<1e21?e.toFixed(0):String(e)}function c(e,t){let n=`tbl_`+(e.normalize(`NFKD`).replace(/[^\w]+/g,`_`).replace(/^_+|_+$/g,``).toLowerCase().slice(0,40)||`data`),r=new Set(Array.from(t,e=>e.toLowerCase()));if(!r.has(n))return n;for(let e=2;;e++){let t=`${n}_${e}`;if(!r.has(t))return t}}function l(e){return e.op===`blank`||e.op===`notBlank`||e.value!==void 0&&e.value!==null&&String(e.value).trim()!==``}function u(e){return`${e.tableId}::${e.column}::${e.datePart??``}`}function d(e,t){return e.tableId===t.tableId&&e.column===t.column&&(e.datePart??null)===(t.datePart??null)}function f(e,t){return e.datePart?`integer`:t.find(t=>t.id===e.tableId)?.columns.find(t=>t.name===e.column)?.dataType??`other`}function p(e,t){switch(e.datePart){case`year`:return`year(${t})`;case`quarter`:return`quarter(${t})`;case`month`:return`month(${t})`;case`day`:return`day(${t})`;default:return t}}var m=/^\d{4}-\d{2}-\d{2}$/,h=/^\d{4}-\d{2}-\d{2}[ T]\d{2}:\d{2}(:\d{2}(\.\d+)?)?$/;function g(e){return typeof e==`number`?new Date(e).toISOString().slice(0,10):typeof e==`string`&&(m.test(e)||h.test(e))?e.slice(0,10):null}function _(e){if(typeof e==`number`)return new Date(e).toISOString().replace(`T`,` `).replace(`Z`,``);if(typeof e==`string`){if(h.test(e))return e.replace(`T`,` `);if(m.test(e))return`${e} 00:00:00`}return null}function v(e,t){if(e===null)return`NULL`;switch(t){case`integer`:case`decimal`:{if(typeof e==`string`&&/^-?\d+$/.test(e.trim())){let t=e.trim().replace(/^(-?)0+(?=\d)/,`$1`);if(!Number.isSafeInteger(Number(t)))return t}let t=typeof e==`number`?e:Number(e);return Number.isFinite(t)?s(t):null}case`boolean`:return typeof e==`boolean`?e?`TRUE`:`FALSE`:e===`true`||e===`false`?e.toUpperCase():null;case`date`:{let t=g(e);return t?`DATE ${o(t)}`:null}case`datetime`:{let t=_(e);return t?`TIMESTAMP ${o(t)}`:null}default:return o(String(e))}}function y(e,t,n){switch(e.kind){case`in`:case`notIn`:{let r=e.values.some(e=>e===null),i=e.values.filter(e=>e!==null).map(e=>v(e,n)).filter(e=>e!==null),a=[];i.length&&a.push(`${t} IN (${i.join(`, `)})`),r&&a.push(`${t} IS NULL`);let o=a.length?`(${a.join(` OR `)})`:`FALSE`;return e.kind===`in`?o:r?`(NOT ${o})`:`(NOT COALESCE(${o}, FALSE))`}case`range`:{let r=[],{min:i,max:a}=e,s=!!e.minExclusive,c=!!e.maxExclusive;if(n===`datetime`){if(i!=null){if(typeof i==`string`&&m.test(i))r.push(s?`${t} >= TIMESTAMP ${o(`${i} 00:00:00`)} + INTERVAL 1 DAY`:`${t} >= TIMESTAMP ${o(`${i} 00:00:00`)}`);else{let e=_(i);e&&r.push(`${t} ${s?`>`:`>=`} TIMESTAMP ${o(e)}`)}}if(a!=null){if(typeof a==`string`&&m.test(a))r.push(c?`${t} < TIMESTAMP ${o(`${a} 00:00:00`)}`:`${t} < TIMESTAMP ${o(`${a} 00:00:00`)} + INTERVAL 1 DAY`);else{let e=_(a);e&&r.push(`${t} ${c?`<`:`<=`} TIMESTAMP ${o(e)}`)}}}else{let e=i==null?null:v(i,n),o=a==null?null:v(a,n);e&&r.push(`${t} ${s?`>`:`>=`} ${e}`),o&&r.push(`${t} ${c?`<`:`<=`} ${o}`)}return r.length?`(${r.join(` AND `)})`:`TRUE`}case`conditions`:{let r=e.conditions.filter(l).map(e=>x(e,t,n));return r.length?`(${r.join(e.join===`or`?` OR `:` AND `)})`:`TRUE`}}}var b=e=>e===`text`||e===`other`;function x(e,t,n){let r=b(n),i=r?`(${t} IS NULL OR ${t} = '')`:`(${t} IS NULL)`;if(e.op===`blank`)return i;if(e.op===`notBlank`)return`(NOT ${i})`;let a=`lower(CAST(${t} AS VARCHAR))`,s=o(String(e.value??``).toLowerCase());switch(e.op){case`contains`:return`COALESCE(contains(${a}, ${s}), FALSE)`;case`notContains`:return`(${t} IS NULL OR NOT contains(${a}, ${s}))`;case`startsWith`:return`COALESCE(starts_with(${a}, ${s}), FALSE)`;case`notStartsWith`:return`(${t} IS NULL OR NOT starts_with(${a}, ${s}))`}let c=r?s:v(e.value??null,n);if(c===null||c===`NULL`)return e.op===`neq`?`TRUE`:`FALSE`;let l=r?`lower(${t})`:t,u={eq:`=`,neq:`<>`,gt:`>`,gte:`>=`,lt:`<`,lte:`<=`}[e.op];return e.op===`neq`?`(${t} IS NULL OR ${l} <> ${c})`:`COALESCE(${l} ${u} ${c}, FALSE)`}function S(e){return e.kind===`range`?e.min==null&&e.max==null:e.kind===`conditions`?!e.conditions.some(l):e.kind===`notIn`&&e.values.length===0}var C=3.5,w=.6745,T=1.253314;function E(e){let t=Number(e?.threshold),n=Number.isFinite(t)?Math.min(10,Math.max(1,t)):C,r=Math.round(Number(e?.window)),i=Number.isFinite(r)?Math.min(51,Math.max(3,r)):5;return i%2==0&&(i+=i===51?-1:1),{threshold:n,window:i}}function D(e,t){let n=t.map(e=>`CAST(${e} AS BIGINT)`);switch(e){case`month`:return`(${n[0]} * 12 + ${n[1]} - 1)`;case`quarter`:return`(${n[0]} * 4 + ${n[1]} - 1)`;case`year`:return n[0];case`day`:return`date_diff('day', DATE '1970-01-01', CAST(${t[0]} AS DATE))`}}function O(e){return e===`month`?12:e===`quarter`?4:null}function k(e,t){return`CASE WHEN ${e} > 0 THEN ${e} / ${w} WHEN ${t} > 0 THEN ${t} * ${T} ELSE 0 END`}function A(e,t){return`CASE WHEN ${e} > 0 THEN 'mad' WHEN ${t} > 0 THEN 'meanad' ELSE 'zero' END`}function j(e){return`CAST(${s(e)} AS DOUBLE)`}function M(e){if(!e.ordinalColumn)throw Error(`PlannedQuery tanpa kolom ordinal`);return a(e.ordinalColumn)}function N(e){let{base:t,options:n}=e,r=M(t),i=t.keyColumns.map((e,t)=>`k${t}`),o=t.keyColumns.map((e,t)=>`${a(e)} AS k${t}`),s=a(t.measureColumns[e.measureIndex]),c=i.length?i.map(e=>`${e} IS NULL`).join(` OR `):`FALSE`,l=(n.window-1)/2,u=j(n.threshold),d=e.period?D(e.period,i):`CAST(NULL AS BIGINT)`,f=O(e.period),p=i.map(e=>`res.${e}`);return`WITH src AS (
${t.sql}
),
all_rows AS (
  SELECT ${r} AS ord, ${[...o,`CAST(${s} AS DOUBLE) AS y`].join(`, `)} FROM src
),
pts AS (
  SELECT row_number() OVER (ORDER BY ord) AS i, ${[...i,`y`].join(`, `)}, ${d} AS pidx
  FROM all_rows WHERE NOT (${c}) AND y IS NOT NULL
),
win AS (
  SELECT *,
    median(y) OVER (ORDER BY i ROWS BETWEEN ${l} PRECEDING AND ${l} FOLLOWING) AS mm,
    lag(y) OVER (ORDER BY i) AS prev_y,
    lag(pidx) OVER (ORDER BY i) AS prev_pidx
  FROM pts
),
res AS (SELECT *, y - mm AS r, y - prev_y AS d FROM win),
rc AS (SELECT median(r) AS c_r, median(d) AS c_d, count(*) AS n, count(d) AS n_d FROM res),
rs AS (
  SELECT median(abs(r - c_r)) AS mad_r, avg(abs(r - c_r)) AS meanad_r, median(abs(d - c_d)) AS mad_d, avg(abs(d - c_d)) AS meanad_d
  FROM res CROSS JOIN rc
),
sc AS (
  SELECT rc.*, rs.mad_r, rs.mad_d,
    ${k(`rs.mad_r`,`rs.meanad_r`)} AS s_r, ${A(`rs.mad_r`,`rs.meanad_r`)} AS kind_r,
    ${k(`rs.mad_d`,`rs.meanad_d`)} AS s_d, ${A(`rs.mad_d`,`rs.meanad_d`)} AS kind_d
  FROM rc CROSS JOIN rs
),
bk AS (SELECT count(*) AS bk_rows, CASE WHEN count(*) = 1 THEN max(y) END AS bk_y FROM all_rows WHERE ${c}),
scored AS (
  SELECT res.*, sc.*, bk.*,
    CASE WHEN sc.s_r > 0 THEN (res.r - sc.c_r) / sc.s_r ELSE 0 END AS z,
    CASE WHEN res.d IS NULL THEN NULL WHEN sc.s_d > 0 THEN (res.d - sc.c_d) / sc.s_d ELSE 0 END AS z_d
  FROM res CROSS JOIN sc CROSS JOIN bk
)
SELECT res.i, ${p.length?`${p.join(`, `)}, `:``}res.y,
  res.mm + res.c_r AS expected,
  res.mm + res.c_r - ${u} * res.s_r AS lower,
  res.mm + res.c_r + ${u} * res.s_r AS upper,
  res.z,
  CASE WHEN res.n >= 10 AND res.z > ${u} THEN 1 WHEN res.n >= 10 AND res.z < -${u} THEN -1 ELSE 0 END AS anomaly,
  res.prev_y, res.d AS delta,
  CASE WHEN res.prev_y IS NOT NULL AND res.prev_y <> 0 THEN res.d / abs(res.prev_y) END AS pct,
  res.z_d,
  CASE WHEN res.n >= 10 AND res.z_d > ${u} THEN 1 WHEN res.n >= 10 AND res.z_d < -${u} THEN -1 ELSE 0 END AS big,
  res.pidx - res.prev_pidx - 1 AS gap,
  ${f?`ly.y`:`CAST(NULL AS DOUBLE)`} AS ly_y,
  res.n, res.c_r, res.mad_r, res.s_r, res.kind_r, res.n_d, res.c_d, res.mad_d, res.s_d, res.kind_d, res.bk_rows, res.bk_y
FROM scored AS res${f?`\nLEFT JOIN pts AS ly ON ly.pidx = res.pidx - ${f}`:``}
ORDER BY res.i`}var P=e=>typeof e==`number`?e:typeof e==`string`&&e.trim()!==``&&Number.isFinite(Number(e))?Number(e):null,F=e=>P(e)===1?1:P(e)===-1?-1:null,I=e=>e===`mad`||e===`meanad`?e:`zero`;function L(e,t){let n=e.columns.indexOf(t);if(n<0)throw Error(`kolom ${t} tidak ada`);return n}function R(e,t){let n=t=>L(e,t),r={i:n(`i`),y:n(`y`),expected:n(`expected`),lower:n(`lower`),upper:n(`upper`),z:n(`z`),anomaly:n(`anomaly`),prev:n(`prev_y`),delta:n(`delta`),pct:n(`pct`),zd:n(`z_d`),big:n(`big`),gap:n(`gap`),ly:n(`ly_y`)},i=e.rows.map(e=>({index:P(e[r.i])??0,keys:Array.from({length:t},(t,r)=>e[n(`k${r}`)]??null),value:P(e[r.y])??0,expected:P(e[r.expected])??0,lower:P(e[r.lower])??0,upper:P(e[r.upper])??0,z:P(e[r.z])??0,anomaly:F(e[r.anomaly]),prev:P(e[r.prev]),delta:P(e[r.delta]),pct:P(e[r.pct]),zDelta:P(e[r.zd]),bigChange:F(e[r.big]),gap:P(e[r.gap]),lastYear:P(e[r.ly])})),a=e.rows[0],o=(e,t,r,i,o)=>a?{n:P(a[n(e)])??0,center:P(a[n(t)]),mad:P(a[n(r)]),scale:P(a[n(i)])??0,kind:I(a[n(o)])}:{n:0,center:null,mad:null,scale:0,kind:`zero`},s=o(`n`,`c_r`,`mad_r`,`s_r`,`kind_r`);return{points:i,residual:s,change:o(`n_d`,`c_d`,`mad_d`,`s_d`,`kind_d`),enough:s.n>=10,blankKeyRows:a?P(a[n(`bk_rows`)])??0:0,blankKeyValue:a?P(a[n(`bk_y`)]):null}}function z(e,t,n){let r=e.keyColumns.map((e,t)=>`k${t}`),i=e.keyColumns.map((e,t)=>`${a(e)} AS k${t}`),o=a(e.measureColumns[t]),s=j(n.threshold);return`WITH src AS (
${e.sql}
),
pts AS (SELECT ${[...i,`CAST(${o} AS DOUBLE) AS y`].join(`, `)} FROM src),
v AS (SELECT * FROM pts WHERE y IS NOT NULL),
c AS (SELECT median(y) AS c, count(*) AS n FROM v),
s AS (SELECT median(abs(y - c)) AS mad, avg(abs(y - c)) AS meanad FROM v CROSS JOIN c),
sc AS (SELECT c.*, s.mad, ${k(`s.mad`,`s.meanad`)} AS s, ${A(`s.mad`,`s.meanad`)} AS kind FROM c CROSS JOIN s),
scored AS (SELECT v.*, sc.*, CASE WHEN sc.s > 0 THEN (v.y - sc.c) / sc.s ELSE 0 END AS z FROM v CROSS JOIN sc)
SELECT ${r.length?`${r.join(`, `)}, `:``}y, z,
  CASE WHEN n >= 5 AND z > ${s} THEN 1 WHEN n >= 5 AND z < -${s} THEN -1 ELSE 0 END AS outlier,
  n, c, mad, s, kind, (SELECT count(*) FROM src) AS src_rows
FROM scored
ORDER BY abs(z) DESC, y DESC, ${r.map(e=>`${e} ASC NULLS LAST`).join(`, `)||`1`}`}function B(e,t){let n=t=>L(e,t),r=e.rows.map(e=>({keys:Array.from({length:t},(t,r)=>e[n(`k${r}`)]??null),value:P(e[n(`y`)])??0,z:P(e[n(`z`)])??0,outlier:F(e[n(`outlier`)])})),i=e.rows[0],a=i?{n:P(i[n(`n`)])??0,center:P(i[n(`c`)]),mad:P(i[n(`mad`)]),scale:P(i[n(`s`)])??0,kind:I(i[n(`kind`)])}:{n:0,center:null,mad:null,scale:0,kind:`zero`};return{values:r,summary:a,enough:a.n>=5,sourceRows:i?P(i[n(`src_rows`)])??0:0}}function V(e,t,n,r,i){let o=e.keyColumns,s=a(o[n]),c=a(e.measureColumns[t]),l=t=>{let r=[];for(let i=0;i<n;i++){let n=v(t[i]??null,e.keyTypes[i]??`text`);if(n===null)return null;r.push(`${a(o[i])} IS NOT DISTINCT FROM ${n}`)}return r.join(` AND `)||`TRUE`},u=l(r),d=l(i);return!u||!d?null:`WITH src AS (
${e.sql}
),
a AS (SELECT ${s} AS dkey, CAST(${c} AS DOUBLE) AS y FROM src WHERE ${u}),
b AS (SELECT ${s} AS dkey, CAST(${c} AS DOUBLE) AS y FROM src WHERE ${d}),
j AS (
  SELECT COALESCE(a.dkey, b.dkey) AS dkey, a.y AS ya, b.y AS yb, COALESCE(b.y, 0) - COALESCE(a.y, 0) AS delta
  FROM a FULL OUTER JOIN b ON a.dkey IS NOT DISTINCT FROM b.dkey
)
SELECT dkey, ya, yb, delta, sum(delta) OVER () AS sum_delta, count(*) OVER () AS n, (SELECT count(*) FROM src) AS src_rows
FROM j
ORDER BY delta DESC, dkey ASC NULLS LAST`}function H(e){let t=t=>L(e,t),n=e.rows.map(e=>({key:e[t(`dkey`)]??null,from:P(e[t(`ya`)]),to:P(e[t(`yb`)]),delta:P(e[t(`delta`)])??0})),r=e.rows[0];return{rows:n,sumDelta:r?P(r[t(`sum_delta`)])??0:0,sourceRows:r?P(r[t(`src_rows`)])??0:0}}var U=5e3,W=1e3,G=5e4,K={series:`series`,total:`total`,category:`cat:`,contribution:`contrib:`},q=`anomaly`,J=e=>Array.from({length:e},(e,t)=>({kind:`key`,index:t,dir:`asc`}));function Y(e,t,n,r,i,a){let o=e.plan(t,[n],r,{sort:J(t.length),ordinal:!0,limit:5001});return{...o,sql:N({base:o,measureIndex:0,options:i,period:a})}}var X={year:0,quarter:1,month:2,day:3},ee={year:`year`,quarter:`quarter`,month:`month`,day:`day`};function Z(e,t){if(t)return t;let n=e[0];if(!n||n.kind!==`column`)return`month`;let r=null;for(let t of e)t.kind===`column`&&t.tableId===n.tableId&&t.column===n.column&&t.datePart&&(r===null||X[t.datePart]>X[r])&&(r=t.datePart);return r?ee[r]:`month`}function te(e,t,r){let i=t[0];if(!i||i.kind!==`column`)return null;let a={kind:`column`,tableId:i.tableId,column:i.column},o=e.resolve(a);if(!n(o.dataType))return{keys:[e.resolve(i)],column:o,grain:null};let s=Z(t,r),c=t=>e.resolve({...a,datePart:t});switch(s){case`year`:return{keys:[c(`year`)],column:o,grain:s,period:`year`};case`quarter`:return{keys:[c(`year`),c(`quarter`)],column:o,grain:s,period:`quarter`};case`month`:return{keys:[c(`year`),c(`month`)],column:o,grain:s,period:`month`};case`day`:return{keys:[o],column:o,grain:s,...o.dataType===`date`?{period:`day`}:{}}}}function Q(e,t){return`${K.contribution}${e}@${JSON.stringify([t.from.keys,t.to.keys])}`}function $(e,t){let n=e.points;if(n.length<2)return null;if(t){let e=JSON.stringify(t),r=n.findIndex(t=>JSON.stringify(t.keys)===e);if(r>=1)return{from:n[r-1],to:n[r],focused:!0}}return{from:n[n.length-2],to:n[n.length-1],focused:!1}}function ne(e,t,n,r,i,a,o){let s=t.options.insight,c=E(s),l=te(e,t.fields.axis??[],s?.grain),u={};return u[K.total]=e.plan([],[r],a),l&&(u[K.series]=Y(e,l.keys,r,a,c,l.period)),i.forEach((t,n)=>{let i=e.plan([t],[r],a,{sort:J(1),limit:1001});u[`${K.category}${n}`]={...i,sql:z(i,0,c)}}),{plans:u,info:{measure:n,time:l,dims:i,options:c,focus:o},followUp:t=>{let n=t[K.series];if(!l||!n||!i.length)return{};let s=$(R(n,l.keys.length),o);if(!s||s.to.value===s.from.value)return{};let c={};return i.forEach((t,n)=>{let i=e.plan([...l.keys,t],[r],a,{sort:J(l.keys.length+1),limit:50001}),o=V(i,0,l.keys.length,s.from.keys,s.to.keys);o&&(c[Q(n,s)]={...i,sql:o})}),c}}}export{t as A,u as C,s as D,o as E,i as M,r as O,p as S,a as T,S as _,U as a,v as b,$ as c,C as d,B as f,l as g,E as h,G as i,n as j,e as k,ne as l,R as m,K as n,Q as o,H as p,W as r,Z as s,q as t,Y as u,y as v,c as w,f as x,d as y};