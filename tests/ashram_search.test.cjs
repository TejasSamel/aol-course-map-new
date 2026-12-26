// Run from the repository root: node --test tests/ashram_search.test.cjs
const { readFileSync } = require("node:fs");
const path = require("node:path");
const assert = require("node:assert/strict");
const { test } = require("node:test");

const html = readFileSync(path.join(__dirname, "../website/index.html"), "utf8");
const start = html.indexOf("    let allCourses = [];");
const end = html.indexOf("    // Keep the map and floating controls aligned", start);
assert.ok(start >= 0 && end > start, "Map search script boundaries changed");

const event = (id, title, type) => ({
  event_id: id, course_name: title, course_type: type, ashram_name: "Bangalore Ashram",
  state: "Karnataka", workflow_status: "approved", visibility: "public",
  course_dates: { start: "2027-01-30 06:30", end: "2027-02-01 18:00" },
  registration_link: "https://programs.vvmvp.org/events/" + id + "/"
});
const fixture = {
  ashrams: [{ name: "Bangalore Ashram", city: "Bangalore", latitude: 12.8, longitude: 77.5 }],
  records: [
    event("5370", "Experiential Wisdom With Gurudev", "Experiential Wisdom Series"),
    event("5371", "Volunteer Training Program with Hari Sir", "Volunteer Training Program"),
    event("5372", "Intuition Process for Kids", "Intuition Process for Kids"),
    event("5373", "Online Home- Grown Home Cooked with Binay Kumar Ji (02, 03 & 9th January 2027)", "Home Grown - Home Cooked"),
    event("5374", "test", "Happiness Program")
  ]
};
const evaluate = new Function("payload", "L", "console", html.slice(start, end) + String.raw`
  allCourses = loadAshramProgrammes(payload, payload.ashrams);
  allCourses.push({ title: "Satsang", city: "Bangalore", is_ashram_programme: false });
  prepareSearchIndexes();
  selectedCourseCategories = new Set(COURSE_CATEGORY_ORDER.filter(category =>
    allCourses.some(course => getCoursePresentation(course)?.category === category)));
  function search(query) {
    const smart = parseSmartCourseSearch(query);
    return allCourses.filter(course => {
      if (smart?.ashramCampus && clean(course.ashram_registry_name).toLowerCase() !== smart.ashramCampus.toLowerCase()) return false;
      if (smart?.isAshramSearch && !course.is_ashram_programme) return false;
      return courseMatches(course, query.toLowerCase(), smart, !!smart?.ashramCampus) &&
        matchesCourseTypeSelection(course, smart, true);
    }).map(course => course.event_id);
  }
  const target = allCourses.find(course => course.event_id === "5370");
  return {
    search,
    target: getCoursePresentation(target),
    all: matchesCourseTypeSelection(target, null, true),
    focused: matchesCourseTypeSelection(target, null, false),
    excludedRegular: getCoursePresentation(allCourses.find(course => course.title === "Satsang")) === null,
    teachers: knownTeacherSearchNames,
    placeholder: allCourses.some(course => course.title === "test"),
    register: target.register_url
  };
`);
const result = evaluate(fixture, { divIcon: options => options }, { info() {} });

test("special programme: exact, teacher, campus and date searches", () => {
  for (const q of [
    "Experiential Wisdom", "Experiential Wisdom with Gurudev", "Gurudev",
    "Experiential Wisdom in Bangalore", "Experiential Wisdom Bangalore Ashram",
    "Experiential Wisdom 30 January 2027", "Experiential Wisdom 30 Jan 2027"
  ]) assert.deepEqual(result.search(q), ["5370"], q);
  assert.deepEqual(result.search("Experiential Wisdom 2 February 2027"), []);
  assert.equal(result.register, "https://programs.vvmvp.org/events/5370/");
});
test("source type fallback and unrelated special programmes", () => {
  assert.deepEqual(result.search("Volunteer Training Program"), ["5371"]);
  assert.deepEqual(result.search("VTP"), ["5371"]);
  assert.deepEqual(result.search("IP Kids"), ["5372"]);
  assert.deepEqual(result.search("Home Grown Home Cooked"), ["5373"]);
  assert.ok(result.teachers.includes("binay kumar"));
  assert.ok(!result.teachers.some(name => /\d/.test(name)));
});
test("All includes Ashram specials; focused filters and regular exclusions remain", () => {
  assert.equal(result.target.category, "Ashram Programmes");
  assert.equal(result.all, true);
  assert.equal(result.focused, false);
  assert.equal(result.excludedRegular, true);
  assert.equal(result.placeholder, false);
});
