const fs = require('node:fs');
const path = require('node:path');
const html=fs.readFileSync(path.join(__dirname,'../website/index.html'),'utf8');
const data=JSON.parse(fs.readFileSync(path.join(__dirname,'../website/course_map_data.json'),'utf8'));
// Independent point-in-polygon implementation for the published national geometry.
const boundary=JSON.parse(fs.readFileSync(path.join(__dirname,'../website/india-boundary-simplified.geojson'),'utf8'));
const polygons=boundary.features.flatMap(({geometry:g})=>g.type==='Polygon'?[g.coordinates]:g.coordinates).map(rings=>{
 const x=rings[0].map(p=>p[0]),y=rings[0].map(p=>p[1]);
 return {rings,minX:Math.min(...x),maxX:Math.max(...x),minY:Math.min(...y),maxY:Math.max(...y)};
});
function inRing(x,y,r){let inside=false;for(let i=0,j=r.length-1;i<r.length;j=i++){
 const [a,b]=r[i],[c,d]=r[j];if((b>y)!==(d>y)&&x<(c-a)*(y-b)/(d-b)+a)inside=!inside;
}return inside;}
function inIndia(course){const x=parseFloat(course.final_map_longitude),y=parseFloat(course.final_map_latitude);
 return polygons.some(p=>x>=p.minX&&x<=p.maxX&&y>=p.minY&&y<=p.maxY&&inRing(x,y,p.rings[0])&&!p.rings.slice(1).some(r=>inRing(x,y,r)));
}
const script=html.slice(html.indexOf('    let allCourses = [];'),html.indexOf('    // Keep the map and floating controls aligned'));
const selection=html.slice(html.indexOf('      const searchLocations = smartSearch &&',html.indexOf('    function renderMarkers()')),html.indexOf('      const ashramGroups = new Map();',html.indexOf('    function renderMarkers()')));
const voice=html.slice(html.indexOf('        const normalizeVoiceCourseWords ='),html.indexOf('        const scoreVoiceHypothesis ='));
const boot=`
const fetchedCourses=payload.courses;
 `+html.slice(html.indexOf('        const verifiedAshramLocations ='),html.indexOf('        const fetchedAshramProgrammes ='))+`
const fetchedAshramProgrammes=loadAshramProgrammes(payload.ashram_programmes,payload.ashrams);
const regularIndiaCourses=fetchedCourses.filter(c=>!isAshramVenue(c)).filter(inIndia);
const ashramIndiaProgrammes=fetchedAshramProgrammes.filter(inIndia);
const indiaToday=currentIndiaCalendarDay();
const finite=c=>Number.isFinite(Number(c.final_map_latitude))&&Number.isFinite(Number(c.final_map_longitude));
allCourses=deduplicateCrossSourceCourses([...regularIndiaCourses,...ashramIndiaProgrammes].filter(c=>finite(c)&&isCurrentCourse(c,indiaToday)),payload.ashrams);
`+html.slice(html.indexOf('        const canonicalTeacherNames ='),html.indexOf('        const outsideIndiaCount ='))+`
isInsideIndia=inIndia;
buildCitySuggestionIndex(); buildPincodeSearchIndex(); prepareSearchIndexes();
selectedCourseCategories=new Set(COURSE_CATEGORY_ORDER.filter(c=>allCourses.some(x=>getCoursePresentation(x)?.category===c)));
courseMarkerEntries=allCourses.map(course=>({course,lat:Number(course.final_map_latitude),lng:Number(course.final_map_longitude)}));
function run(q,point,selected) {
 const initial=selectedCourseCategories; if(selected)selectedCourseCategories=new Set(selected);
 userLocationMarker=point?{getLatLng:()=>point}:null;
 const searchTerm=q.toLowerCase(),smartSearch=parseSmartCourseSearch(q);let usedNearbyFallback=false;
 `+selection+`
 selectedCourseCategories=initial;
 return {smart:smartSearch,rows:resultEntries.map(e=>e.course),nearby:usedNearbyFallback};
}
return {allCourses,run,knownTeacherSearchNames,citySuggestionIndex,knownCourseSearchTerms,COURSE_CATEGORY_ORDER,getCoursePresentation,canonicalCityName,courseMatchesSearchLocation,normalizeVoiceCourseWords,parseSmartCourseSearch,parseCourseDate,parseSearchDate,distanceBetweenCoordinatesKm, getSearchCityCentre,courseMatchesPincode,getCoursePincode,courseMatches, isCurrentCourse,normalizeTeacherSearchName,deduplicateCrossSourceCourses,getKailashCourseLinks};`;
module.exports=new Function('payload','L','console','inIndia',script+voice+boot)(data,{divIcon:x=>x},{info(){},warn(){},error(){}},inIndia);
