import{test}from"node:test";import assert from"node:assert/strict";import{parseHash,toHash}from"../router.js";
test("root resolves to home",()=>{assert.deepEqual(parseHash(""),{name:"home",param:null,query:{}});assert.deepEqual(parseHash("#/"),{name:"home",param:null,query:{}});});
test("route and path parameter parse",()=>{assert.deepEqual(parseHash("#/study"),{name:"study",param:null,query:{}});assert.deepEqual(parseHash("#/lessons/fr-u1-l1"),{name:"lessons",param:"fr-u1-l1",query:{}});});
test("query parameters parse and serialize",()=>{assert.deepEqual(parseHash("#/study?domain=food"),{name:"study",param:null,query:{domain:"food"}});assert.equal(toHash("study",null,{domain:"food"}),"#/study?domain=food");});
test("toHash builds route",()=>{assert.equal(toHash("home"),"#/");assert.equal(toHash("study"),"#/study");assert.equal(toHash("lessons","fr-u1-l1"),"#/lessons/fr-u1-l1");});
