'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
global.window = global;
for (const name of ['calendar-algorithms','calendar-extensions','calendar-core','data-export']) require('../'+name);

test('曜日3方式を西暦1年1月1日（月曜）からグレゴリオ暦の全周期で照合', () => {
  let index=0;
  for (let year=1;year<=400;year++) {
    for (const {month,days} of CalendarCore.buildYearData(year).months) {
      for (const {date,weekday,weekdayIndexInMonth} of days) {
        const expected=(++index)%7;
        assert.equal(weekday, expected);
        assert.equal(weekdayIndexInMonth, Math.ceil(date/7));
        for (const f of Object.values(CalendarAlgorithms)) assert.equal(f(year,month,date),expected);
      }
    }
  }
  assert.equal(index,146097);
});
test('対象年の範囲と日付変更線の移動による欠落日', () => {
  for (const year of [0,1.1,10000,NaN,'2026']) assert.throws(()=>CalendarCore.buildYearData(year),RangeError);
  assert.throws(()=>CalendarAlgorithmManager.setCalendarAlgorithm('constructor'));
  for (const f of Object.values(CalendarAlgorithms)) {
    assert.equal(f(9999,12,31),5);
    assert.equal(f(2011,12,30),5);
  }
});
test('拡張データに含まれるカンマ、引用符、改行を保持', () => {
  HolidayProvider.install({getHolidaysForYear:()=>({'2-29':{name:'a,"b"\r\nc'}})});
  const data = CalendarCore.buildYearData(2024);
  assert.ok(DataExport.toCSV(data).includes('"a,""b""\r\nc"'));
  assert.ok(DataExport.toYAML(data).includes(JSON.stringify('a,"b"\r\nc')));
  assert.deepEqual(JSON.parse(DataExport.toJSON(data)),data);
});
