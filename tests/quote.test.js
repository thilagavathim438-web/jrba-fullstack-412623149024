
const test = require("node:test");
const assert = require("node:assert/strict");

const {
    todayISO,
    slotLabel,
    formatRupees,
    buildQuoteUrl,
    quoteSummary
} = require("../static/quote.js");

test("todayISO uses Indian Standard Time", () => {
    const result = todayISO(new Date("2026-12-14T20:00:00Z"));
    assert.equal(result, "2026-12-15");
});

test("slotLabel formats evening hours", () => {
    assert.equal(slotLabel(18), "6 PM");
});

test("formatRupees formats Indian currency", () => {
    assert.equal(formatRupees(1200), "₹1,200");
});

test("buildQuoteUrl uses the correct start_hour parameter", () => {
    const url = buildQuoteUrl(1, "2026-12-12", 18, 2);
    assert.match(url, /start_hour=18/);
});

test("quoteSummary displays the correct total", () => {
    const quote = {
        lines: [{ hour: 18, rate: 1500 }],
        subtotal: 1500,
        gst: 270,
        total: 1770
    };

    assert.equal(
        quoteSummary(quote),
        "1 hour: ₹1,500 + GST ₹270 = ₹1,770"
    );
});
