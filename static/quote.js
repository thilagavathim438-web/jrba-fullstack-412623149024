
// quote.js - price-quote helpers for the booking page
// AI-assisted, checked by me

function todayISO(now) {
    now = now || new Date();
    const istDate = new Date(now.getTime() + 5.5 * 60 * 60 * 1000);
    return istDate.toISOString().slice(0, 10);
}

function slotLabel(hour) {
    const suffix = hour < 12 ? "AM" : "PM";
    const h = hour % 12 === 0 ? 12 : hour % 12;
    return h + " " + suffix;
}

function formatRupees(amount) {
    return "₹" + Number(amount).toLocaleString("en-IN");
}

function buildQuoteUrl(courtId, playDate, startHour, hours) {
    const params = new URLSearchParams({
        court_id: courtId,
        date: playDate,
        start_hour: startHour,
        hours: hours
    });
    return "/api/quote?" + params.toString();
}

function quoteSummary(quote) {
    const label = quote.lines.length === 1
        ? "1 hour"
        : quote.lines.length + " hours";

    return label + ": " + formatRupees(quote.subtotal) +
        " + GST " + formatRupees(quote.gst) +
        " = " + formatRupees(quote.total);
}

if (typeof module !== "undefined") {
    module.exports = {
        todayISO,
        slotLabel,
        formatRupees,
        buildQuoteUrl,
        quoteSummary
    };
}
