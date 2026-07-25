import{_ as he,E as m,y as v,f as N,A as B,C as Y,a as S,I as ue,Z as k,o as me,T as pe,Q as U,b as y,B as be,c as ge,w as fe,U as xe}from"./cad-simple-viewer-CkS-TA2t.js";async function ve(n,e={}){const{createSimpleUiPlugin:t}=await he(async()=>{const{createSimpleUiPlugin:o}=await Promise.resolve().then(()=>Dt);return{createSimpleUiPlugin:o}},void 0,import.meta.url);await n.loadPlugin(t(e))}const we="1.5.8",ye={version:we};class V{constructor(e,t="layers"){this.dockPanel=e,this.layersTabId=t,this.handleCloseLayerManager=()=>{this.hide()},U.on("close-layer-manager",this.handleCloseLayerManager)}toggleFromCommand(){this.dockPanel.hasTab(this.layersTabId)&&this.dockPanel.open(this.layersTabId)}hide(){this.dockPanel.close()}refreshLocale(){this.dockPanel.refreshLocale()}destroy(){U.off("close-layer-manager",this.handleCloseLayerManager)}}class ke{toggleFromCommand(){var e;(e=this.current)==null||e.toggleFromCommand()}hide(){var e;(e=this.current)==null||e.hide()}refreshLocale(){var e;(e=this.current)==null||e.refreshLocale()}}class Ce extends me{constructor(e){super(),this.actions=e}async execute(e){this.actions.prepare(),this.actions.toggle()}}const Me='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="currentColor" d="M10.4379 15.2979h.002l4.86-4.86-9.722-4.86 4.86 9.72Zm7.562-5.298-3.434 3.434 3.2 3.2-1.132 1.132-3.2-3.2-3.434 3.434-7.6-15.6 15.6 7.6Z"/></svg>',Pe='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="currentColor" d="M15.08 12.8537l.002-.002V5.5897c0-.422-.652-.414-.652 0v3.466c0 .938-1.482.95-1.482 0v-4.83c0-.414-.6381-.414-.6381 0h-.014v4.83c.014.95-1.482.95-1.482 0V3.4437c0-.42-.638-.414-.638 0v5.612c0 .95-1.494.95-1.494 0V4.2317c0-.408-.64-.42-.64 0v6.756c0 .802-1.094 1.088-1.494.388-.26-.446-.518-.892-.776-1.338-.338-.482-1.1-.15-.794.38.326.566.652 1.132.978 1.698.006.012.014.026.02.04.552.946 1.106 1.89 1.658 2.834.19.3.422.578.666.802h-.006c.672.61 1.528.964 2.418 1.052.888.06 1.7921-.124 2.5601-.612.3-.19.572-.416.816-.68.326-.368.57-.776.734-1.204.176-.482.258-.97.258-1.494Zm-.91-8.608-.004-.002c.958-.38 2.058.244 2.058 1.346v7.266c0 .652-.108 1.29-.332 1.894-.216.564-.53 1.114-.964 1.576-.318.34-.666.632-1.046.884-.978.612-2.1461.862-3.2601.774-1.128-.102-2.228-.564-3.098-1.352-.326-.292-.612-.646-.87-1.034-.558-.96-1.114-1.92-1.672-2.88l-.012-.028c-.326-.568-.652-1.138-.978-1.706-.59-1.018.068-2.186 1.156-2.336.536-.074 1.126.116 1.562.72.026.028.04.062.054.096.04.074.082.146.122.218V4.2337c0-1.176 1.244-1.788 2.202-1.278.42-1.278 2.378-1.264 2.792-.014.9721-.51 2.2221.102 2.2221 1.284v.06c.022-.014.046-.026.068-.04Z"/></svg>',Ee='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="currentColor" d="M9.3333 14.125 5.875 10.6667V14.125H9.3333Zm4.7917-3.4583-3.4583 3.4583H14.125V10.6667ZM10.6667 5.875 14.125 9.3333V5.875H10.6667ZM5.875 9.3333 9.3333 5.875H5.875V9.3333Zm9.2083 5.475c1.2333-1.3 1.9083-3.0333 1.9083-4.825-.0083-3.325-2.35-6.1833-5.6083-6.8417C8.125 2.4833 4.85 4.2 3.55 7.2583c-1.3 3.0583-.275 6.6083 2.4583 8.5 2.725 1.8917 6.4167 1.6 8.8167-.6917.0917-.0833.175-.175.2583-.2583Zm1.2583.5917 2.575 2.575c-.3167.3167-.625.625-.9417.9417-.8583-.8583-1.7167-1.7167-2.575-2.575-3.4083 2.9-8.4917 2.5917-11.525-.6917S.9417 7.275 4.1083 4.1083C7.2667.9417 12.3667.8417 15.65 3.875s3.5917 8.1167.6917 11.525Z"/></svg>',Le='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="currentColor" d="M15.0833 14.8083c1.2333-1.3 1.9083-3.0333 1.9083-4.825-.0083-3.325-2.35-6.1833-5.6083-6.8417C8.125 2.4833 4.85 4.2 3.55 7.2583c-1.3 3.0583-.275 6.6083 2.4583 8.5 2.725 1.8917 6.4167 1.6 8.8167-.6917.0917-.0833.175-.175.2583-.2583Zm1.2583.5917 2.575 2.575c-.3167.3167-.625.625-.9417.9417-.8583-.8583-1.7167-1.7167-2.575-2.575-3.4083 2.9-8.4917 2.5917-11.525-.6917C.8417 12.3667.9417 7.275 4.1083 4.1083 7.2667.9417 12.3667.8417 15.65 3.875s3.5917 8.1167.6917 11.525Zm-3.55-2.6083V7.2083H7.2083v5.5833h5.5833ZM5.875 5.875h8.25v8.25H5.875V5.875Z"/></svg>',Te='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 512 512"><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="32" d="m434.8 137.65l-149.36-68.1c-16.19-7.4-42.69-7.4-58.88 0L77.3 137.65c-17.6 8-17.6 21.09 0 29.09l148 67.5c16.89 7.7 44.69 7.7 61.58 0l148-67.5c17.52-8 17.52-21.1-.08-29.09M160 308.52l-82.7 37.11c-17.6 8-17.6 21.1 0 29.1l148 67.5c16.89 7.69 44.69 7.69 61.58 0l148-67.5c17.6-8 17.6-21.1 0-29.1l-79.94-38.47"/><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="32" d="m160 204.48l-82.8 37.16c-17.6 8-17.6 21.1 0 29.1l148 67.49c16.89 7.7 44.69 7.7 61.58 0l148-67.49c17.7-8 17.7-21.1.1-29.1L352 204.48"/></svg>',Se='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="currentColor" fill-rule="evenodd" d="M1.5 7h17v6h-17Z M4.25 7h1v2.5h-1Z M7.5 7h.75v1.5H7.5Z M10.25 7h1v2.5h-1Z M13.5 7h.75v1.5H13.5Z M16.25 7h1v2.5h-1Z"/></svg>',Oe='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><circle cx="4" cy="15" r="1.6" fill="currentColor"/><circle cx="16" cy="5" r="1.6" fill="currentColor"/><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" d="M5.4 13.6 14.6 6.4"/><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" d="M3 15h2.8M16 5h-2.8"/></svg>',Be='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M4 16a8 8 0 0 1 12-5"/><path fill="currentColor" d="M16 9h2v2h-2z"/></svg>',Ie='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M4 6h8v8H4z"/><path fill="currentColor" d="M12 12h4v4h-4z" opacity=".5"/></svg>',ze='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M4 14a8 8 0 0 1 12-8"/></svg>',De='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" d="M3 13h14"/><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" d="M6 11v4M9.5 12v2M13 11v4M16.5 12v2"/><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" d="M6.5 5.5 13.5 12.5M13.5 5.5 6.5 12.5"/></svg>',Ae='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="7" fill="currentColor"/><rect x="14" y="14" width="7" height="7" fill="none" stroke="currentColor" stroke-width="1"/><path d="M12 4a8 8 0 0 1 7.25 7.25" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round"/><path d="M20.75 10 L17.25 10 L19 12.5 Z" fill="currentColor"/><path d="M12 20a8 8 0 0 1-8-8" fill="none" stroke="currentColor" stroke-width="1" stroke-linecap="round"/><path d="M6 14 L2.5 14 L4 11 Z" fill="currentColor"/></svg>',Re='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><rect x="4" y="6" width="11" height="10" rx="1.2" fill="none" stroke="currentColor" stroke-width="1.5"/><path fill="currentColor" d="M7 14.5 13.5 8l1.5 1.5-6.5 6.5H7v-1.5Z"/><path fill="currentColor" d="M13.2 7.3 15 5.5l1.5 1.5-1.8 1.8-1.5-1.5Z"/></svg>',He='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M4 14c2-4 4-6 8-8 2-1 4 0 4 2"/></svg>',Ne='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><rect x="4" y="5" width="12" height="10" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',Ue='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M5 12c0-2 1-4 4-4 1-2 4-2 5 0 2 0 3 2 3 4"/></svg>',Ve='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><circle cx="10" cy="10" r="6" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',We='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="currentColor" d="M10 4C5 4 1.73 7.11 1 10c.73 2.89 4 6 9 6s8.27-3.11 9-6c-.73-2.89-4-6-9-6Zm0 10a4 4 0 1 1 0-8 4 4 0 0 1 0 8Z"/></svg>',Ze='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="currentColor" d="M2 2l16 16M10 6c3.5 0 6.5 2 7.8 4-1 1.6-3 3.4-5.8 4.1M6.2 6.3C3.8 7.4 2.2 9.1 1.2 10c1.3 2.9 5 6 8.8 6 1.2 0 2.3-.3 3.3-.7"/></svg>',$e='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><circle cx="10" cy="10" r="4" fill="currentColor"/><path fill="none" stroke="currentColor" stroke-width="1.5" d="M10 2v2M10 16v2M2 10h2M16 10h2M4.2 4.2l1.4 1.4M14.4 14.4l1.4 1.4M4.2 15.8l1.4-1.4M14.4 5.6l1.4-1.4"/></svg>',Fe='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="currentColor" d="M10 3a7 7 0 1 0 0 14 9 9 0 0 1 0-14Z"/></svg>',je='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><rect x="4" y="7" width="10" height="10" rx="1.2" fill="none" stroke="currentColor" stroke-width="1.5"/><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" d="M11 4h5v5"/><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" d="M10 5 16 11"/></svg>',_e='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="currentColor" d="M4 3h12v14H4V3Zm2 2v2h8V5H6Zm0 4v6h8V9H6Z"/></svg>',qe='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="currentColor" d="M5 3h7l3 3v11H5V3Zm6 0v3h3"/><text x="6" y="16" fill="currentColor" font-size="5" font-family="Arial">PDF</text></svg>',Ke='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="none" stroke="currentColor" stroke-width="1.5" d="M4 4h12v12H4z"/><circle cx="8" cy="10" r="2" fill="currentColor"/></svg>',X='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><rect x="3" y="3" width="14" height="14" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="15" y="5" width="1.5" height="10" rx=".5" fill="currentColor"/></svg>',Q='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><rect x="3" y="3" width="14" height="3" rx=".5" fill="currentColor"/><rect x="5" y="8" width="10" height="9" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',J='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><rect x="5" y="3" width="10" height="9" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="3" y="14" width="14" height="3" rx=".5" fill="currentColor"/></svg>',ee='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><rect x="3" y="3" width="3" height="14" rx=".5" fill="currentColor"/><rect x="8" y="5" width="9" height="10" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',te='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><rect x="5" y="5" width="9" height="10" rx="1" fill="none" stroke="currentColor" stroke-width="1.5"/><rect x="14" y="3" width="3" height="14" rx=".5" fill="currentColor"/></svg>',Ge='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" d="M5 5l10 10M15 5 5 15"/></svg>',Ye='<svg xmlns="http://www.w3.org/2000/svg" width="1em" height="1em" viewBox="0 0 20 20"><circle cx="10" cy="4" r="1.5" fill="currentColor"/><circle cx="10" cy="10" r="1.5" fill="currentColor"/><circle cx="10" cy="16" r="1.5" fill="currentColor"/></svg>',Xe='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M10 6.5 5.5 11h9L10 6.5Z"/></svg>',Qe='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M10 13.5 14.5 9h-9L10 13.5Z"/></svg>',Je='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M13.5 10 9 14.5V5.5L13.5 10Z"/></svg>',et='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M6.5 10 11 14.5V5.5L6.5 10Z"/></svg>';function C(n){if(typeof n=="function")return n();if(n instanceof HTMLElement)return n.cloneNode(!0);const e=document.createElement("span");return e.className="ml-ex-ui-icon",e.innerHTML=n,e}function tt(n){const e=n.id??"toolbar-layout-switcher",t=`layout-${n.currentId}`;return{id:e,label:n.label??"Toolbar Layout",icon:n.icon??X,requiresDocument:!1,childIcon:"selected",selectedChildId:t,children:n.presets.map(o=>({id:`layout-${o.id}`,label:o.label,action:()=>n.onSelect(o.id)}))}}function oe(n,e){return[e,{type:"separator",id:"toolbar-layout-switcher-separator"},...n]}function ot(n={}){var e,t,o,i,l,r,s,a,c,d,u,h,b,p;const g=((e=n.dockPanel)==null?void 0:e.enabled)===!0;return{host:n.host,dockPanel:{enabled:g,defaultOpen:((t=n.dockPanel)==null?void 0:t.defaultOpen)??!1,defaultSide:((o=n.dockPanel)==null?void 0:o.defaultSide)??"left",defaultHeight:((i=n.dockPanel)==null?void 0:i.defaultHeight)??240,defaultWidth:((l=n.dockPanel)==null?void 0:l.defaultWidth)??280},toolbar:{enabled:((r=n.toolbar)==null?void 0:r.enabled)??!0,placement:((s=n.toolbar)==null?void 0:s.placement)??"right",items:((a=n.toolbar)==null?void 0:a.items)??"default",appendItems:(c=n.toolbar)==null?void 0:c.appendItems,appendItemsAfter:(d=n.toolbar)==null?void 0:d.appendItemsAfter,appendItemsBefore:(u=n.toolbar)==null?void 0:u.appendItemsBefore,collapsible:((h=n.toolbar)==null?void 0:h.collapsible)??!1,defaultCollapsed:((b=n.toolbar)==null?void 0:b.defaultCollapsed)??!1,edgeOffset:((p=n.toolbar)==null?void 0:p.edgeOffset)??8},shouldCreateDockPanel:g}}function W(n,e){var t;if(e)return e;const o=(t=m.instance.curView)==null?void 0:t.container,i=o==null?void 0:o.parentElement;return i&&(i===n||n.contains(i))?i:n}const it=["top","bottom","left","right"],nt={top:Q,bottom:J,left:ee,right:te},lt={top:"toolbar.placementTop",bottom:"toolbar.placementBottom",left:"toolbar.placementLeft",right:"toolbar.placementRight"};function rt(n){return{id:"toolbar-placement",label:"toolbar.placement",icon:X,requiresDocument:!1,childIcon:"selected",selectedChildId:`placement-${(n==null?void 0:n.getPlacement())??"right"}`,children:it.map(e=>({id:`placement-${e}`,label:lt[e],icon:nt[e],requiresDocument:!1,action:()=>n==null?void 0:n.setPlacement(e)}))}}function at(){var n;const e=(n=m.instance.curDocument)==null?void 0:n.database;if(!e)return!0;const t=new fe(e).getAnnotationLayer(),o=e.tables.layerTable.getAt(t);return o?!o.isOff:!0}function ie(n){const e=()=>(n==null?void 0:n.getTheme())??"light",t=()=>{const o=e()==="dark"?"light":"dark";n==null||n.setTheme(o)};return[{id:"select",label:"toolbar.select",icon:Me,command:"select"},{id:"pan",label:"toolbar.pan",icon:Pe,command:"pan"},{id:"zoom-extent",label:"toolbar.zoomExtent",icon:Ee,command:`zoom
all`},{id:"zoom-window",label:"toolbar.zoomWindow",icon:Le,command:`zoom
window`},{id:"layer",label:"toolbar.layer",icon:Te,command:"layer"},{id:"measure",label:"toolbar.measure",icon:Se,children:[{id:"measure-distance",label:"toolbar.measureDistance",icon:Oe,command:"measuredistance"},{id:"measure-angle",label:"toolbar.measureAngle",icon:Be,command:"measureangle"},{id:"measure-area",label:"toolbar.measureArea",icon:Ie,command:"measurearea"},{id:"measure-arc",label:"toolbar.measureArc",icon:ze,command:"measurearc"},{id:"clear-measurements",label:"toolbar.clearMeasurements",icon:De,command:"clearmeasurements"}]},{id:"export",label:"toolbar.export",icon:je,children:[{id:"export-html",label:"toolbar.exportHtml",icon:_e,command:"chtml"},{id:"export-pdf",label:"toolbar.exportPdf",icon:qe,command:"cpdf"},{id:"export-svg",label:"toolbar.exportSvg",icon:Ke,command:"csvg"}]},{id:"annotation",label:"toolbar.annotation",icon:Re,minOpenMode:k.Review,children:[{id:"rev-freedraw",label:"toolbar.revFreehand",icon:He,command:"sketch"},{id:"rev-rect",label:"toolbar.revRect",icon:Ne,command:"revrect"},{id:"rev-cloud",label:"toolbar.revCloud",icon:Ue,command:"revcloud"},{id:"rev-circle",label:"toolbar.revCircle",icon:Ve,command:"revcircle"}]},{id:"rev-vis",minOpenMode:k.Review,toggle:{getValue:at,on:{label:"toolbar.showAnnotation",icon:We,command:"revvis"},off:{label:"toolbar.hideAnnotation",icon:Ze,command:"revvis"}}},{type:"separator",id:"sep-settings"},{id:"switch-bg",label:"toolbar.switchBg",icon:Ae,command:"switchbg",minOpenMode:k.Review},rt(n),{id:"theme",requiresDocument:!1,toggle:{getValue:()=>e()==="light",on:{label:"toolbar.themeLight",icon:$e,action:t},off:{label:"toolbar.themeDark",icon:Fe,action:t}}},{id:"locale",requiresDocument:!1,toggle:{getValue:()=>((n==null?void 0:n.getLocale())??"en")==="en",on:{label:"toolbar.localeEn",icon:'<span style="font-size:10px;font-weight:700;line-height:1">EN</span>',action:()=>n==null?void 0:n.toggleLocale()},off:{label:"toolbar.localeZh",icon:'<span style="font-size:10px;font-weight:700;line-height:1">中</span>',action:()=>n==null?void 0:n.toggleLocale()}}}]}function f(n){return"type"in n&&n.type==="separator"}function st(n){return"preset"in n&&typeof n.preset=="string"}function dt(n){return{type:"separator",id:n}}function ct(n){return{preset:n}}function I(n,e){return n.some(t=>f(t)?!1:t.id===e?!0:t.children?I(t.children,e):!1)}function ne(n,e){var t;for(const o of n)f(o)||(e.set(o.id,o),(t=o.children)!=null&&t.length&&ne(o.children,e))}function z(n,e){return n.flatMap(t=>{const o=ht(t,e);return o?[o]:[]})}function ht(n,e){var t;if(f(n))return{type:"separator",id:n.id??`separator-${Math.random().toString(36).slice(2,9)}`};if(st(n)){const i=e.get(n.preset);return i?le(i):(console.warn(`[cad-simple-ui-plugin] Unknown toolbar preset "${n.preset}".`),null)}const o=n;return(t=o.children)!=null&&t.length?{...o,children:z(o.children,e)}:o}function le(n){var e;return(e=n.children)!=null&&e.length?{...n,children:n.children.map(t=>le(t))}:{...n}}function re(n){const e=new Map;return ne(ie(n),e),e}function ut(n,e,t){if(!e.length)return n;const o=(t==null?void 0:t.before)??(t==null?void 0:t.after);if(!o)return[...n,...e];const i=n.findIndex(r=>r.id===o);if(i===-1)return[...n,...e];const l=t!=null&&t.before?i:i+1;return[...n.slice(0,l),...e,...n.slice(l)]}function Z(n,e){var t;const o=n??{},i=re(e);let l;return o.items==="default"||o.items==null?l=ie(e):l=z(o.items,i),(t=o.appendItems)!=null&&t.length&&(l=ut(l,z(o.appendItems,i),{after:o.appendItemsAfter,before:o.appendItemsBefore})),l}function mt(n,e){return n.minOpenMode==null?!0:e>=n.minOpenMode}function $(n){if(f(n)||!n.toggle)return n;const e=n.toggle.getValue()?n.toggle.on:n.toggle.off;return{...n,...e,id:n.id,toggle:n.toggle}}function pt(n,e){var t;if(!((t=n.children)!=null&&t.length))return;const o=[e,n.selectedChildId].filter(i=>!!i);for(const i of o){const l=n.children.find(r=>r.id===i);if(l)return l}return n.children[0]}function bt(n,e){var t;const o=$(n);if(o.childIcon!=="selected"||!((t=o.children)!=null&&t.length))return o;const i=pt(o,e);if(!i)return o;const l=$(i);return{...o,icon:l.icon??o.icon}}function gt(n){return f(n)?!1:n.requiresDocument!=null?n.requiresDocument:!!(n.command||n.anchorAction)}function ft(n){return n.disabled==null?!1:typeof n.disabled=="function"?n.disabled():n.disabled}function D(n,e){return n.filter(t=>f(t)||mt(t,e)).map(t=>{var o;if(f(t)||!((o=t.children)!=null&&o.length))return t;const i=D(t.children,e);return{...t,children:i}}).filter(t=>f(t)?!0:!t.children||t.children.length>0||t.command||t.action||t.anchorAction||t.toggle)}function F(n,e){var t;if(e)return e;const o=(t=m.instance.curView)==null?void 0:t.container;return o&&(o===n||n.contains(o))?o:n}const ae="SimpleUiPlugin",xt={ACAD:{layer:{description:"Opens or closes the layer manager dock panel"}}},vt={ACAD:{layer:{description:"打开或关闭图层管理器停靠面板"}}},wt={"toolbar.select":"Select","toolbar.pan":"Pan","toolbar.zoomExtent":"Zoom Extents","toolbar.zoomWindow":"Zoom Window","toolbar.layer":"Layer Manager","toolbar.measure":"Measure","toolbar.measureDistance":"Measure Distance","toolbar.measureAngle":"Measure Angle","toolbar.measureArea":"Measure Area","toolbar.measureArc":"Measure Arc Length","toolbar.clearMeasurements":"Clear Measurements","toolbar.switchBg":"Switch Background","toolbar.annotation":"Annotation","toolbar.revFreehand":"Freehand Sketch","toolbar.revRect":"Rectangle Review","toolbar.revCloud":"Revision Cloud","toolbar.revCircle":"Circle Review","toolbar.showAnnotation":"Show Annotations","toolbar.hideAnnotation":"Hide Annotations","toolbar.export":"Export","toolbar.exportHtml":"Export HTML","toolbar.exportPdf":"Export PDF","toolbar.exportSvg":"Export SVG","toolbar.placement":"Toolbar Position","toolbar.placementTop":"Top","toolbar.placementBottom":"Bottom","toolbar.placementLeft":"Left","toolbar.placementRight":"Right","toolbar.themeLight":"Switch to Dark Theme","toolbar.themeDark":"Switch to Light Theme","toolbar.localeEn":"English (switch to Chinese)","toolbar.localeZh":"中文 (switch to English)","toolbar.collapse":"Collapse toolbar","toolbar.expand":"Expand toolbar","layerManager.title":"Layer Manager","layerManager.name":"Name","layerManager.on":"On","layerManager.color":"Color","layerManager.currentLayer":"Current layer","layerManager.zoomToLayer":"Zoomed to layer: {layer}","layerManager.sortByNameAsc":"Sort by name ascending","layerManager.sortByNameDesc":"Sort by name descending","layerManager.sortByNameNone":"Clear name sort","colorPicker.title":"Select Color","colorPicker.index":"Color Index: ","colorPicker.rgb":"RGB: ","colorPicker.input":"Color","colorPicker.inputPlaceholder":"1-255 or #RRGGBB","colorPicker.ok":"OK","colorPicker.cancel":"Cancel","dockPanel.close":"Close panel","dockPanel.dockSide":"Dock side","dockPanel.dockTop":"Dock to top","dockPanel.dockBottom":"Dock to bottom","dockPanel.dockLeft":"Dock to left","dockPanel.dockRight":"Dock to right","dockPanel.moreTabs":"More tabs","dockPanel.tab.layers":"Layers"},yt={"toolbar.select":"选择","toolbar.pan":"平移","toolbar.zoomExtent":"缩放至范围","toolbar.zoomWindow":"窗口缩放","toolbar.layer":"图层管理器","toolbar.measure":"测量","toolbar.measureDistance":"测量距离","toolbar.measureAngle":"测量角度","toolbar.measureArea":"测量面积","toolbar.measureArc":"测量弧长","toolbar.clearMeasurements":"清除测量","toolbar.switchBg":"切换背景","toolbar.annotation":"审阅标注","toolbar.revFreehand":"自由手绘","toolbar.revRect":"矩形标注","toolbar.revCloud":"修订云线","toolbar.revCircle":"圆形标注","toolbar.showAnnotation":"显示标注","toolbar.hideAnnotation":"隐藏标注","toolbar.export":"导出","toolbar.exportHtml":"导出 HTML","toolbar.exportPdf":"导出 PDF","toolbar.exportSvg":"导出 SVG","toolbar.placement":"工具栏位置","toolbar.placementTop":"上方","toolbar.placementBottom":"下方","toolbar.placementLeft":"左侧","toolbar.placementRight":"右侧","toolbar.themeLight":"切换为深色主题","toolbar.themeDark":"切换为浅色主题","toolbar.localeEn":"English（切换为中文）","toolbar.localeZh":"中文（切换为 English）","toolbar.collapse":"收起工具栏","toolbar.expand":"展开工具栏","layerManager.title":"图层管理器","layerManager.name":"名称","layerManager.on":"开","layerManager.color":"颜色","layerManager.currentLayer":"当前图层","layerManager.zoomToLayer":"已缩放至图层：{layer}","layerManager.sortByNameAsc":"按名称升序排序","layerManager.sortByNameDesc":"按名称降序排序","layerManager.sortByNameNone":"取消名称排序","colorPicker.title":"选择颜色","colorPicker.index":"颜色索引：","colorPicker.rgb":"RGB：","colorPicker.input":"颜色","colorPicker.inputPlaceholder":"1-255 或 #RRGGBB","colorPicker.ok":"确定","colorPicker.cancel":"取消","dockPanel.close":"关闭面板","dockPanel.dockSide":"停靠位置","dockPanel.dockTop":"停靠在顶部","dockPanel.dockBottom":"停靠在底部","dockPanel.dockLeft":"停靠在左侧","dockPanel.dockRight":"停靠在右侧","dockPanel.moreTabs":"更多标签页","dockPanel.tab.layers":"图层"},A="simpleUi";let j=!1;function _(n){const e={};for(const[t,o]of Object.entries(n)){const i=t.split(".");let l=e;for(let r=0;r<i.length-1;r++){const s=i[r],a=l[s];(!a||typeof a=="string")&&(l[s]={}),l=l[s]}l[i[i.length-1]]=o}return e}function se(){j||(v.mergeLocaleMessage("en",{command:xt,[A]:_(wt)}),v.mergeLocaleMessage("zh",{command:vt,[A]:_(yt)}),j=!0)}class de{t(e,t){const o=`${A}.${e}`,i=v.t(o,{fallback:e});return t?Object.keys(t).reduce((l,r)=>l.replace(`{${r}}`,t[r]),i):i}}function q(n){const e=n.getAttribute("data-ml-ui-theme");if(e==="light"||e==="dark")return e}function K(n){const e=S.instance().getVar(B.COLORTHEME,n);return Y(e)?"light":"dark"}class kt{constructor(e,t){this.host=e,this.onThemeChanged=t,this.handleSysVarChanged=o=>{var i;const l=(i=m.instance.curDocument)==null?void 0:i.database;!l||o.database!==l||o.name.toLowerCase()===B.COLORTHEME.toLowerCase()&&this.applyTheme(Y(o.newVal)?"light":"dark")},this.handleDocumentActivated=o=>{this.applyTheme(K(o.doc.database))}}start(){this.syncFromCurrentSource(),S.instance().events.sysVarChanged.addEventListener(this.handleSysVarChanged),m.instance.events.documentActivated.addEventListener(this.handleDocumentActivated)}stop(){S.instance().events.sysVarChanged.removeEventListener(this.handleSysVarChanged),m.instance.events.documentActivated.removeEventListener(this.handleDocumentActivated)}getTheme(){return q(this.host)??"dark"}setTheme(e){var t;const o=(t=m.instance.curDocument)==null?void 0:t.database;if(o){S.instance().setVar(B.COLORTHEME,e==="light"?1:0,o);return}this.applyTheme(e)}syncFromCurrentSource(){var e;const t=(e=m.instance.curDocument)==null?void 0:e.database;if(t){this.applyTheme(K(t));return}q(this.host)}applyTheme(e){var t;ue(e,this.host),(t=this.onThemeChanged)==null||t.call(this)}}const R="ml-ex-ui-styles";function O(){if(document.getElementById(R))return;const n=document.createElement("style");n.id=R,n.textContent=`
    .ml-ex-ui-toolbar {
      position: absolute;
      z-index: 30;
      display: flex;
      gap: 4px;
      padding: 6px;
      background: var(--ml-ui-bg, #ffffff);
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      box-shadow: var(--ml-ui-shadow, 0 2px 6px rgba(0, 0, 0, 0.12));
      border-radius: 6px;
      box-sizing: border-box;
      --ml-ex-ui-toolbar-btn-size: 32px;
    }

    .ml-ex-ui-toolbar-host {
      position: relative;
    }

    .ml-ex-ui-toolbar.is-horizontal {
      flex-direction: row;
      align-items: center;
    }

    .ml-ex-ui-toolbar.is-vertical {
      flex-direction: column;
      align-items: stretch;
    }

    .ml-ex-ui-toolbar.is-disabled {
      opacity: 0.55;
      pointer-events: none;
    }

    .ml-ex-ui-toolbar[hidden] {
      display: none !important;
    }

    .ml-ex-ui-toolbar.is-collapsed .ml-ex-ui-toolbar-btn:not(.ml-ex-ui-toolbar-collapse-btn),
    .ml-ex-ui-toolbar.is-collapsed .ml-ex-ui-toolbar-separator {
      display: none;
    }

    .ml-ex-ui-toolbar-collapse-btn {
      box-sizing: border-box;
      padding: 0;
      flex-shrink: 0;
    }

    .ml-ex-ui-toolbar.is-vertical .ml-ex-ui-toolbar-collapse-btn {
      min-width: var(--ml-ex-ui-toolbar-btn-size);
      width: auto;
      min-height: calc(var(--ml-ex-ui-toolbar-btn-size) / 2);
      height: calc(var(--ml-ex-ui-toolbar-btn-size) / 2);
      margin-top: -4px;
      margin-bottom: -4px;
    }

    .ml-ex-ui-toolbar.is-horizontal .ml-ex-ui-toolbar-collapse-btn {
      min-height: var(--ml-ex-ui-toolbar-btn-size);
      height: auto;
      min-width: calc(var(--ml-ex-ui-toolbar-btn-size) / 2);
      width: calc(var(--ml-ex-ui-toolbar-btn-size) / 2);
      margin-left: -4px;
      margin-right: -4px;
    }

    .ml-ex-ui-toolbar-collapse-btn .ml-ex-ui-icon svg {
      width: calc(var(--ml-ex-ui-toolbar-btn-size) / 2);
      height: calc(var(--ml-ex-ui-toolbar-btn-size) / 2);
    }

    .ml-ex-ui-toolbar-separator {
      flex: 0 0 auto;
      background: var(--ml-ui-border, #dcdfe6);
    }

    .ml-ex-ui-toolbar.is-horizontal .ml-ex-ui-toolbar-separator {
      width: 1px;
      align-self: stretch;
      margin: 2px 4px;
      min-height: 24px;
    }

    .ml-ex-ui-toolbar.is-vertical .ml-ex-ui-toolbar-separator {
      height: 1px;
      width: auto;
      margin: 4px 2px;
      min-width: 24px;
    }

    .ml-ex-ui-toolbar-btn {
      position: relative;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      box-sizing: border-box;
      min-width: var(--ml-ex-ui-toolbar-btn-size);
      min-height: var(--ml-ex-ui-toolbar-btn-size);
      padding: 4px;
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      border-radius: 4px;
      background: var(--ml-ui-bg, #ffffff);
      color: var(--ml-ui-text, #303133);
      cursor: pointer;
      font-size: 12px;
    }

    .ml-ex-ui-toolbar-btn:hover:not(:disabled) {
      border-color: var(--ml-ui-accent, #409eff);
      color: var(--ml-ui-accent, #409eff);
    }

    .ml-ex-ui-toolbar-btn:disabled {
      opacity: 0.45;
      cursor: not-allowed;
    }

    .ml-ex-ui-toolbar-btn.has-children::after {
      content: '';
      position: absolute;
      width: 0;
      height: 0;
      border-style: solid;
    }

    .ml-ex-ui-toolbar.is-right .ml-ex-ui-toolbar-btn.has-children::after {
      left: 2px;
      top: 50%;
      margin-top: -4px;
      border-width: 4px 5px 4px 0;
      border-color: transparent var(--ml-ui-text-muted, #606266) transparent transparent;
    }

    .ml-ex-ui-toolbar.is-left .ml-ex-ui-toolbar-btn.has-children::after {
      right: 2px;
      top: 50%;
      margin-top: -4px;
      border-width: 4px 0 4px 5px;
      border-color: transparent transparent transparent var(--ml-ui-text-muted, #606266);
    }

    .ml-ex-ui-toolbar.is-top .ml-ex-ui-toolbar-btn.has-children::after {
      bottom: 2px;
      left: 50%;
      margin-left: -4px;
      border-width: 5px 4px 0 4px;
      border-color: var(--ml-ui-text-muted, #606266) transparent transparent transparent;
    }

    .ml-ex-ui-toolbar.is-bottom .ml-ex-ui-toolbar-btn.has-children::after {
      top: 2px;
      left: 50%;
      margin-left: -4px;
      border-width: 0 4px 5px 4px;
      border-color: transparent transparent var(--ml-ui-text-muted, #606266) transparent;
    }

    .ml-ex-ui-icon {
      display: inline-flex;
      width: 18px;
      height: 18px;
      align-items: center;
      justify-content: center;
    }

    .ml-ex-ui-icon svg {
      width: 18px;
      height: 18px;
    }

    .ml-ex-ui-dropdown {
      position: fixed;
      z-index: 100;
      min-width: 160px;
      padding: 4px;
      background: var(--ml-ui-bg, #ffffff);
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      box-shadow: var(--ml-ui-shadow, 0 6px 18px rgba(0, 0, 0, 0.35));
      border-radius: 6px;
    }

    .ml-ex-ui-dropdown-item {
      display: flex;
      align-items: center;
      gap: 8px;
      width: 100%;
      padding: 6px 8px;
      border: none;
      border-radius: 4px;
      background: transparent;
      color: var(--ml-ui-text, #303133);
      cursor: pointer;
      font-size: 12px;
      text-align: left;
    }

    .ml-ex-ui-dropdown-item:hover {
      background: var(--ml-ui-border, rgba(0, 0, 0, 0.06));
    }

    .ml-ex-ui-layer-manager {
      position: absolute;
      z-index: 100;
      width: min(280px, calc(100% - 16px));
      max-width: calc(100% - 16px);
      min-height: 120px;
      box-sizing: border-box;
      display: flex;
      flex-direction: column;
      background: var(--ml-ui-bg, #ffffff);
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      box-shadow: var(--ml-ui-shadow, 0 6px 18px rgba(0, 0, 0, 0.35));
      border-radius: 8px;
      overflow: hidden;
      color: var(--ml-ui-text, #303133);
      font-size: 12px;
    }

    .ml-ex-ui-layer-manager.is-compact {
      width: calc(100% - 16px);
      max-width: none;
      border-radius: 12px 12px 8px 8px;
    }

    .ml-ex-ui-layer-manager.is-compact .ml-ex-ui-layer-table th:first-child,
    .ml-ex-ui-layer-manager.is-compact .ml-ex-ui-layer-table td:first-child {
      width: 100%;
      max-width: 0;
    }

    .ml-ex-ui-layer-manager.is-compact .ml-ex-ui-layer-name {
      display: block;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .ml-ex-ui-layer-manager.is-hidden {
      display: none;
    }

    .ml-ex-ui-layer-manager .ml-ex-ui-layer-list {
      flex: 1;
      min-height: 0;
    }

    .ml-ex-ui-layer-manager-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 8px 10px;
      border-bottom: 1px solid var(--ml-ui-border, #dcdfe6);
      user-select: none;
      font-weight: 600;
      flex: 0 0 auto;
    }

    .ml-ex-ui-layer-table-wrap {
      overflow: auto;
      flex: 1;
    }

    .ml-ex-ui-layer-table {
      width: 100%;
      border-collapse: collapse;
    }

    .ml-ex-ui-layer-table th,
    .ml-ex-ui-layer-table td {
      padding: 4px 8px;
      border-bottom: 1px solid var(--ml-ui-border, #dcdfe6);
      text-align: left;
    }

    .ml-ex-ui-layer-table th {
      position: sticky;
      top: 0;
      background: var(--ml-ui-bg, #ffffff);
      z-index: 1;
    }

    .ml-ex-ui-layer-table td.center,
    .ml-ex-ui-layer-table th.center {
      text-align: center;
      vertical-align: middle;
    }

    .ml-ex-ui-layer-name-header.is-sortable {
      padding: 0;
    }

    .ml-ex-ui-layer-name-sort {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      width: 100%;
      margin: 0;
      padding: 4px 8px;
      border: 0;
      background: transparent;
      color: inherit;
      font: inherit;
      text-align: left;
      cursor: pointer;
    }

    .ml-ex-ui-layer-name-sort:hover {
      color: var(--ml-ui-accent, #409eff);
    }

    .ml-ex-ui-layer-name-header.is-sorted-asc .ml-ex-ui-layer-name-sort,
    .ml-ex-ui-layer-name-header.is-sorted-desc .ml-ex-ui-layer-name-sort {
      color: var(--ml-ui-accent, #409eff);
    }

    .ml-ex-ui-layer-sort-indicator {
      display: inline-block;
      min-width: 0.75em;
      font-size: 10px;
      line-height: 1;
      opacity: 0.85;
    }

    .ml-ex-ui-layer-header-on {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
    }

    .ml-ex-ui-layer-header-on span {
      line-height: 1;
    }

    .ml-ex-ui-layer-header-on input[type='checkbox'] {
      margin: 0;
    }

    .ml-ex-ui-layer-name {
      display: inline-flex;
      align-items: center;
      gap: 2px;
    }

    .ml-ex-ui-layer-current-marker {
      color: var(--ml-ui-accent, #409eff);
      font-weight: 600;
    }

    .ml-ex-ui-layer-color {
      display: inline-block;
      width: 20px;
      height: 20px;
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      border-radius: 3px;
      cursor: pointer;
    }

    .ml-ex-ui-color-dialog-backdrop {
      position: fixed;
      inset: 0;
      z-index: 120;
      background: var(--ml-ui-overlay, rgba(0, 0, 0, 0.18));
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .ml-ex-ui-color-dialog {
      width: fit-content;
      max-width: calc(100vw - 24px);
      background: var(--ml-ui-bg, #ffffff);
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      border-radius: 8px;
      box-shadow: var(--ml-ui-shadow, 0 6px 18px rgba(0, 0, 0, 0.35));
      padding: 12px;
      color: var(--ml-ui-text, #303133);
      font-family: Arial, sans-serif;
      font-size: 12px;
    }

    .ml-ex-ui-color-dialog-header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 8px;
    }

    .ml-ex-ui-color-dialog-title {
      font-weight: 600;
    }

    .ml-ex-ui-color-dialog-close {
      border: none;
      background: transparent;
      color: var(--ml-ui-text-muted, #606266);
      cursor: pointer;
      font-size: 16px;
      line-height: 1;
      padding: 2px 6px;
    }

    .ml-ex-ui-aci-picker {
      --ml-ex-ui-aci-cell-size: 12px;
      font-size: 12px;
      font-family: Arial, sans-serif;
    }

    .ml-ex-ui-aci-palette-large {
      display: grid;
      grid-template-columns: repeat(24, var(--ml-ex-ui-aci-cell-size));
      gap: 1px;
      margin-bottom: 6px;
    }

    .ml-ex-ui-aci-palette-small {
      display: grid;
      grid-template-columns: repeat(9, var(--ml-ex-ui-aci-cell-size));
      gap: 1px;
    }

    .ml-ex-ui-aci-palette-gray {
      display: flex;
      align-items: center;
      justify-content: flex-start;
      gap: 4px;
      margin-bottom: 6px;
    }

    .ml-ex-ui-aci-small-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 6px;
    }

    .ml-ex-ui-aci-small-actions {
      display: flex;
      flex-direction: row;
      gap: 4px;
      margin-left: auto;
    }

    .ml-ex-ui-aci-small-actions button {
      font-size: 11px;
      padding: 2px 6px;
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      border-radius: 4px;
      background: var(--ml-ui-bg, #ffffff);
      color: var(--ml-ui-text, #303133);
      cursor: pointer;
    }

    .ml-ex-ui-aci-cell {
      width: var(--ml-ex-ui-aci-cell-size);
      height: var(--ml-ex-ui-aci-cell-size);
      padding: 0;
      border: 1px solid #999;
      cursor: pointer;
      box-sizing: border-box;
    }

    .ml-ex-ui-aci-cell:hover {
      outline: 1px solid #00a8ff;
    }

    .ml-ex-ui-aci-cell.selected {
      outline: 2px solid var(--ml-ui-accent, #409eff);
      outline-offset: -1px;
    }

    .ml-ex-ui-aci-info-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin: 4px 0;
      color: var(--ml-ui-text-muted, #606266);
    }

    .ml-ex-ui-aci-info-left {
      text-align: left;
    }

    .ml-ex-ui-aci-info-right {
      text-align: right;
    }

    .ml-ex-ui-aci-bottom-row {
      display: flex;
      align-items: stretch;
      justify-content: flex-start;
      gap: 8px;
      margin-top: 4px;
    }

    .ml-ex-ui-aci-bottom-left {
      flex: 1;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }

    .ml-ex-ui-aci-input-row {
      display: flex;
      align-items: center;
      gap: 6px;
      margin-top: 4px;
    }

    .ml-ex-ui-aci-input-row input {
      flex: 1;
      padding: 2px 6px;
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      border-radius: 4px;
      background: var(--ml-ui-bg, #ffffff);
      color: var(--ml-ui-text, #303133);
      font-size: 12px;
      font-family: Arial, sans-serif;
    }

    .ml-ex-ui-aci-preview-box {
      width: 32px;
      min-width: 32px;
      margin-left: auto;
      align-self: stretch;
      border: 1px solid #666;
    }

    .ml-ex-ui-dialog-actions {
      display: flex;
      justify-content: flex-end;
      gap: 8px;
      margin-top: 8px;
    }

    .ml-ex-ui-btn {
      padding: 4px 12px;
      border-radius: 4px;
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      background: var(--ml-ui-bg, #ffffff);
      color: var(--ml-ui-text, #303133);
      cursor: pointer;
      font-size: 12px;
    }

    .ml-ex-ui-btn-primary {
      border-color: var(--ml-ui-accent, #409eff);
      background: var(--ml-ui-accent, #409eff);
      color: #fff;
    }

    .ml-ex-ui-toast {
      position: fixed;
      top: 16px;
      left: 50%;
      transform: translateX(-50%);
      z-index: 200;
      padding: 8px 14px;
      border-radius: 6px;
      background: var(--ml-ui-bg, #ffffff);
      color: var(--ml-ui-text, #303133);
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      box-shadow: var(--ml-ui-shadow, 0 2px 6px rgba(0, 0, 0, 0.12));
    }

    .ml-ex-ui-layer-list {
      display: flex;
      flex-direction: column;
      height: 100%;
      min-height: 0;
      overflow: hidden;
    }

    .ml-ex-ui-layer-list .ml-ex-ui-layer-table-wrap {
      flex: 1;
      min-height: 0;
    }

    .ml-ex-ui-host-dock {
      min-height: 0;
      min-width: 0;
    }

    .ml-ex-ui-host-dock:not([class*='ml-ex-ui-host-dock-']) {
      display: flex;
      flex-direction: column;
    }

    .ml-ex-ui-host-dock-top,
    .ml-ex-ui-host-dock-bottom {
      display: flex;
      flex-direction: column;
      min-height: 0;
    }

    .ml-ex-ui-host-dock-left,
    .ml-ex-ui-host-dock-right {
      display: flex;
      flex-direction: row;
      min-width: 0;
      min-height: 0;
    }

    .ml-ex-ui-dock-main {
      flex: 1 1 auto;
      min-height: 0;
      min-width: 0;
      position: relative;
      overflow: hidden;
    }

    .ml-ex-ui-dock-panel {
      --ml-ex-ui-dock-size: 240px;
      display: flex;
      flex-direction: column;
      flex: 0 0 auto;
      background: var(--ml-ui-bg, #ffffff);
      color: var(--ml-ui-text, #303133);
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      font-size: 12px;
      z-index: 25;
      min-height: 0;
      min-width: 0;
      overflow: hidden;
    }

    .ml-ex-ui-dock-panel[data-open='false'] {
      display: none;
    }

    .ml-ex-ui-dock-panel[data-side='bottom'],
    .ml-ex-ui-dock-panel[data-side='top'] {
      width: 100%;
      height: var(--ml-ex-ui-dock-size);
      border-left: none;
      border-right: none;
    }

    .ml-ex-ui-dock-panel[data-side='bottom'] {
      border-bottom: none;
      border-top: none;
    }

    .ml-ex-ui-dock-panel[data-side='top'] {
      border-top: none;
      border-bottom: none;
    }

    .ml-ex-ui-dock-panel[data-side='left'],
    .ml-ex-ui-dock-panel[data-side='right'] {
      flex-direction: row;
      height: 100%;
      width: var(--ml-ex-ui-dock-size);
      border-top: none;
      border-bottom: none;
    }

    .ml-ex-ui-dock-content {
      display: flex;
      flex-direction: column;
      flex: 1 1 auto;
      min-height: 0;
      min-width: 0;
      overflow: hidden;
    }

    .ml-ex-ui-dock-panel[data-side='left'] {
      border-left: none;
      border-right: none;
    }

    .ml-ex-ui-dock-panel[data-side='right'] {
      border-right: none;
      border-left: none;
    }

    .ml-ex-ui-dock-resize-handle {
      flex: 0 0 auto;
      background: transparent;
      touch-action: none;
      z-index: 1;
    }

    .ml-ex-ui-dock-resize-handle:hover,
    .ml-ex-ui-dock-resize-handle:active {
      background: var(--ml-ui-border, rgba(0, 0, 0, 0.08));
    }

    .ml-ex-ui-dock-panel[data-side='bottom'] .ml-ex-ui-dock-resize-handle {
      order: -1;
      width: 100%;
      height: 6px;
      cursor: ns-resize;
      border-top: 1px solid var(--ml-ui-border, #dcdfe6);
    }

    .ml-ex-ui-dock-panel[data-side='top'] .ml-ex-ui-dock-resize-handle {
      order: 2;
      width: 100%;
      height: 6px;
      cursor: ns-resize;
      border-bottom: 1px solid var(--ml-ui-border, #dcdfe6);
    }

    .ml-ex-ui-dock-panel[data-side='left'] .ml-ex-ui-dock-resize-handle {
      order: 2;
      align-self: stretch;
      width: 6px;
      cursor: ew-resize;
      border-right: 1px solid var(--ml-ui-border, #dcdfe6);
    }

    .ml-ex-ui-dock-panel[data-side='right'] .ml-ex-ui-dock-resize-handle {
      order: -1;
      align-self: stretch;
      width: 6px;
      cursor: ew-resize;
      border-left: 1px solid var(--ml-ui-border, #dcdfe6);
    }

    .ml-ex-ui-dock-header {
      display: flex;
      align-items: stretch;
      flex: 0 0 auto;
      border-bottom: 1px solid var(--ml-ui-border, #dcdfe6);
      background: var(--ml-ui-bg, #ffffff);
      min-height: 28px;
    }

    .ml-ex-ui-dock-tabs-wrap {
      display: flex;
      align-items: stretch;
      flex: 1 1 auto;
      min-width: 0;
    }

    .ml-ex-ui-dock-tabs {
      display: flex;
      align-items: stretch;
      flex: 1 1 auto;
      min-width: 0;
      overflow: hidden;
    }

    .ml-ex-ui-dock-tab-overflow-btn {
      flex: 0 0 auto;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 28px;
      border: none;
      border-bottom: 2px solid transparent;
      background: transparent;
      color: var(--ml-ui-text-muted, #606266);
      font-size: 14px;
      line-height: 1;
      cursor: pointer;
    }

    .ml-ex-ui-dock-tab-overflow-btn[hidden] {
      display: none !important;
    }

    .ml-ex-ui-dock-tab-overflow-btn:hover,
    .ml-ex-ui-dock-tab-overflow-btn.is-active {
      color: var(--ml-ui-text, #303133);
      background: var(--ml-ui-border, rgba(0, 0, 0, 0.04));
    }

    .ml-ex-ui-dock-tab-overflow-btn.is-active {
      border-bottom-color: var(--ml-ui-accent, #409eff);
    }

    .ml-ex-ui-dock-tab[hidden] {
      display: none;
    }

    .ml-ex-ui-dock-tab {
      flex: 0 0 auto;
      border: none;
      border-bottom: 2px solid transparent;
      background: transparent;
      color: var(--ml-ui-text-muted, #606266);
      padding: 6px 12px;
      font-size: 12px;
      cursor: pointer;
      white-space: nowrap;
    }

    .ml-ex-ui-dock-tab:hover {
      color: var(--ml-ui-text, #303133);
      background: var(--ml-ui-border, rgba(0, 0, 0, 0.04));
    }

    .ml-ex-ui-dock-tab.is-active {
      color: var(--ml-ui-text, #303133);
      border-bottom-color: var(--ml-ui-accent, #409eff);
    }

    .ml-ex-ui-dock-actions {
      display: flex;
      align-items: center;
      flex: 0 0 auto;
      gap: 2px;
      padding: 0 4px;
    }

    .ml-ex-ui-dock-action-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 28px;
      height: 28px;
      border: none;
      border-radius: 4px;
      background: transparent;
      color: var(--ml-ui-text-muted, #606266);
      cursor: pointer;
    }

    .ml-ex-ui-dock-action-btn:hover {
      background: var(--ml-ui-border, rgba(0, 0, 0, 0.06));
      color: var(--ml-ui-text, #303133);
    }

    .ml-ex-ui-dock-body {
      flex: 1 1 auto;
      min-height: 0;
      min-width: 0;
      overflow: hidden;
      position: relative;
    }

    .ml-ex-ui-dock-tab-panel {
      position: absolute;
      inset: 0;
      overflow: auto;
    }

    .ml-ex-ui-dock-tab-panel[hidden] {
      display: none;
    }

    .ml-ex-ui-dock-side-menu {
      position: fixed;
      z-index: 110;
      min-width: 160px;
      padding: 4px 0;
      background: var(--ml-ui-bg, #ffffff);
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      border-radius: 6px;
      box-shadow: var(--ml-ui-shadow, 0 6px 18px rgba(0, 0, 0, 0.35));
    }

    .ml-ex-ui-dock-side-menu-item {
      display: flex;
      align-items: center;
      gap: 8px;
      width: 100%;
      border: none;
      background: transparent;
      color: var(--ml-ui-text, #303133);
      padding: 6px 12px;
      font-size: 12px;
      cursor: pointer;
      text-align: left;
    }

    .ml-ex-ui-dock-side-menu-item:hover {
      background: var(--ml-ui-border, rgba(0, 0, 0, 0.06));
    }

    .ml-ex-ui-dock-side-menu-item.is-selected {
      color: var(--ml-ui-accent, #409eff);
    }

    .ml-ex-ui-dock-tab-overflow-menu {
      position: fixed;
      z-index: 110;
      min-width: 160px;
      padding: 4px 0;
      background: var(--ml-ui-bg, #ffffff);
      border: 1px solid var(--ml-ui-border, #dcdfe6);
      border-radius: 6px;
      box-shadow: var(--ml-ui-shadow, 0 6px 18px rgba(0, 0, 0, 0.35));
    }

    .ml-ex-ui-dock-tab-overflow-menu-item {
      display: block;
      width: 100%;
      border: none;
      background: transparent;
      color: var(--ml-ui-text, #303133);
      padding: 6px 12px;
      font-size: 12px;
      cursor: pointer;
      text-align: left;
      white-space: nowrap;
    }

    .ml-ex-ui-dock-tab-overflow-menu-item:hover {
      background: var(--ml-ui-border, rgba(0, 0, 0, 0.06));
    }

    .ml-ex-ui-dock-tab-overflow-menu-item.is-selected {
      color: var(--ml-ui-accent, #409eff);
    }

    @media (max-width: ${be}px) {
      .ml-ex-ui-host-dock-left .ml-ex-ui-dock-panel[data-open='true'][data-side='left'],
      .ml-ex-ui-host-dock-right .ml-ex-ui-dock-panel[data-open='true'][data-side='right'] {
        position: absolute;
        inset: 0;
        width: 100%;
        height: 100%;
        z-index: 40;
      }

      .ml-ex-ui-host-dock-left .ml-ex-ui-dock-panel[data-side='left'] .ml-ex-ui-dock-resize-handle,
      .ml-ex-ui-host-dock-right .ml-ex-ui-dock-panel[data-side='right'] .ml-ex-ui-dock-resize-handle {
        display: none;
      }
    }
  `,document.head.appendChild(n)}function Ct(){var n;document.querySelector(".ml-ex-ui-toolbar, .ml-ex-ui-layer-manager, .ml-ex-ui-dock-panel")||(n=document.getElementById(R))==null||n.remove()}const T=120,G=.75,Mt=28;class Pt{constructor(e){this.tabs=new Map,this.overflowTabIds=[],this.resizeStartPos=0,this.resizeStartSize=0,this.handleResizePointerDown=i=>{i.button!==0||!this.isPanelOpen||this.isMobileHorizontalDock()||(i.preventDefault(),this.resizePointerId=i.pointerId,this.resizeStartPos=this.side==="bottom"||this.side==="top"?i.clientY:i.clientX,this.resizeStartSize=this.size,this.resizeHandle.setPointerCapture(i.pointerId),document.addEventListener("pointermove",this.handleResizePointerMove),document.addEventListener("pointerup",this.handleResizePointerUp),document.addEventListener("pointercancel",this.handleResizePointerUp))},this.handleResizePointerMove=i=>{if(this.resizePointerId!==i.pointerId)return;i.preventDefault();const l=this.side==="bottom"?this.resizeStartPos-i.clientY:this.side==="top"?i.clientY-this.resizeStartPos:this.side==="right"?this.resizeStartPos-i.clientX:i.clientX-this.resizeStartPos;this.setSize(this.resizeStartSize+l)},this.handleResizePointerUp=i=>{this.resizePointerId===i.pointerId&&(this.resizePointerId=void 0,this.resizeHandle.hasPointerCapture(i.pointerId)&&this.resizeHandle.releasePointerCapture(i.pointerId),document.removeEventListener("pointermove",this.handleResizePointerMove),document.removeEventListener("pointerup",this.handleResizePointerUp),document.removeEventListener("pointercancel",this.handleResizePointerUp))},this.handleDocumentPointerDown=i=>{i.target instanceof Node&&(this.sideMenuRoot&&!this.sideMenuRoot.contains(i.target)&&!this.sideMenuButton.contains(i.target)&&this.closeSideMenu(),this.overflowMenuRoot&&!this.overflowMenuRoot.contains(i.target)&&!this.overflowButton.contains(i.target)&&this.closeOverflowMenu())},this.host=e.host,this.i18n=e.i18n,this.side=e.defaultSide??"left",this.isPanelOpen=e.defaultOpen??!1,this.defaultHeight=e.defaultHeight??240,this.defaultWidth=e.defaultWidth??280,this.size=this.side==="bottom"||this.side==="top"?this.defaultHeight:this.defaultWidth,O(),this.ensureHostLayout(),this.root=document.createElement("div"),this.root.className="ml-ex-ui-dock-panel",this.root.dataset.side=this.side,this.root.dataset.open=String(this.isPanelOpen),this.resizeHandle=document.createElement("div"),this.resizeHandle.className="ml-ex-ui-dock-resize-handle",this.resizeHandle.addEventListener("pointerdown",this.handleResizePointerDown),this.contentEl=document.createElement("div"),this.contentEl.className="ml-ex-ui-dock-content";const t=document.createElement("div");t.className="ml-ex-ui-dock-header",this.tabsWrap=document.createElement("div"),this.tabsWrap.className="ml-ex-ui-dock-tabs-wrap",this.tabsEl=document.createElement("div"),this.tabsEl.className="ml-ex-ui-dock-tabs",this.tabsEl.setAttribute("role","tablist"),this.overflowButton=document.createElement("button"),this.overflowButton.type="button",this.overflowButton.className="ml-ex-ui-dock-tab-overflow-btn",this.overflowButton.hidden=!0,this.overflowButton.textContent="»",this.overflowButton.title=this.i18n.t("dockPanel.moreTabs"),this.overflowButton.setAttribute("aria-label",this.i18n.t("dockPanel.moreTabs")),this.overflowButton.addEventListener("click",i=>{i.stopPropagation(),this.toggleOverflowMenu()}),this.tabsWrap.appendChild(this.tabsEl),this.tabsWrap.appendChild(this.overflowButton),this.tabOverflowObserver=new ResizeObserver(()=>{this.scheduleUpdateTabOverflow()}),this.tabOverflowObserver.observe(this.tabsWrap);const o=document.createElement("div");o.className="ml-ex-ui-dock-actions",this.sideMenuButton=document.createElement("button"),this.sideMenuButton.type="button",this.sideMenuButton.className="ml-ex-ui-dock-action-btn",this.sideMenuButton.title=this.i18n.t("dockPanel.dockSide"),this.sideMenuButton.setAttribute("aria-label",this.i18n.t("dockPanel.dockSide")),this.sideMenuButton.appendChild(C(Ye)),this.sideMenuButton.addEventListener("click",i=>{i.stopPropagation(),this.toggleSideMenu()}),this.closeButton=document.createElement("button"),this.closeButton.type="button",this.closeButton.className="ml-ex-ui-dock-action-btn",this.closeButton.title=this.i18n.t("dockPanel.close"),this.closeButton.setAttribute("aria-label",this.i18n.t("dockPanel.close")),this.closeButton.appendChild(C(Ge)),this.closeButton.addEventListener("click",()=>this.close()),o.appendChild(this.sideMenuButton),o.appendChild(this.closeButton),t.appendChild(this.tabsWrap),t.appendChild(o),this.bodyEl=document.createElement("div"),this.bodyEl.className="ml-ex-ui-dock-body",this.contentEl.appendChild(t),this.contentEl.appendChild(this.bodyEl),this.root.appendChild(this.contentEl),this.root.appendChild(this.resizeHandle),this.ensureDockMainWrapper(),this.mountToHost(),this.applyLayoutState()}hasTab(e){return this.tabs.has(e)}addTab(e){if(this.tabs.has(e.id)||!e.labelKey&&!e.label)return!1;const t=`ml-ex-ui-dock-tab-${e.id}`,o=`ml-ex-ui-dock-tabpanel-${e.id}`,i=document.createElement("button");i.type="button",i.className="ml-ex-ui-dock-tab",i.id=t,i.setAttribute("role","tab"),i.setAttribute("aria-controls",o),i.dataset.tabId=e.id,i.textContent=this.getTabLabel(e),i.addEventListener("click",()=>{this.openPanel(e.id)});const l=document.createElement("div");return l.className="ml-ex-ui-dock-tab-panel",l.id=o,l.setAttribute("role","tabpanel"),l.setAttribute("aria-labelledby",t),l.dataset.tabId=e.id,l.hidden=!0,l.tabIndex=-1,l.appendChild(e.content),this.tabs.set(e.id,{id:e.id,labelKey:e.labelKey,label:e.label,tabButton:i,panel:l}),this.tabsEl.appendChild(i),this.bodyEl.appendChild(l),this.activeTabId||this.setActiveTab(e.id),this.scheduleUpdateTabOverflow(),!0}reparentTo(e){if(this.host===e){this.ensureMounted(),this.applyLayoutState();return}const t=this.isPanelOpen,o=this.activeTabId;this.closeSideMenu(),this.closeOverflowMenu(),this.releaseDockMainWrapper(),this.root.remove(),this.clearHostLayoutClasses(),this.host=e,this.ensureHostLayout(),this.ensureDockMainWrapper(),this.mountToHost(),this.isPanelOpen=t,o&&this.tabs.has(o)&&this.setActiveTab(o),this.ensureMounted(),this.applyLayoutState()}ensureMounted(){this.root.isConnected||this.mountToHost()}removeTab(e){const t=this.tabs.get(e);if(t){if(t.tabButton.remove(),t.panel.remove(),this.tabs.delete(e),this.activeTabId===e){const o=this.tabs.keys().next().value;this.activeTabId=void 0,o&&this.setActiveTab(o)}this.scheduleUpdateTabOverflow()}}get hasTabs(){return this.tabs.size>0}open(e){e?this.setActiveTab(e):this.activeTabId?this.setActiveTab(this.activeTabId):this.tabs.size>0&&this.setActiveTab(this.tabs.keys().next().value),this.isPanelOpen=!0,this.ensureMounted(),this.applyLayoutState()}close(){this.isPanelOpen=!1,this.closeSideMenu(),this.closeOverflowMenu(),this.applyLayoutState()}toggle(e){if(this.isPanelOpen&&(!e||this.activeTabId===e)){this.close();return}this.open(e)}setSide(e){if(this.side===e)return;const t=this.side;this.side=e,(t==="left"||t==="right")&&(e==="left"||e==="right")||(t==="top"||t==="bottom")&&(e==="top"||e==="bottom")||(this.size=e==="bottom"||e==="top"?this.defaultHeight:this.defaultWidth),this.closeSideMenu(),this.closeOverflowMenu(),this.mountToHost(),this.applyLayoutState(),this.scheduleUpdateTabOverflow()}getMountHost(){return this.host}get isOpen(){return this.isPanelOpen}getSide(){return this.side}getSize(){return this.size}setPanelSize(e){this.setSize(e)}get activeTab(){return this.activeTabId}refreshLocale(){for(const e of this.tabs.values())e.tabButton.textContent=this.getTabLabel(e);this.sideMenuButton.title=this.i18n.t("dockPanel.dockSide"),this.sideMenuButton.setAttribute("aria-label",this.i18n.t("dockPanel.dockSide")),this.closeButton.title=this.i18n.t("dockPanel.close"),this.closeButton.setAttribute("aria-label",this.i18n.t("dockPanel.close")),this.overflowButton.title=this.i18n.t("dockPanel.moreTabs"),this.overflowButton.setAttribute("aria-label",this.i18n.t("dockPanel.moreTabs")),this.sideMenuRoot&&this.renderSideMenuItems(),this.overflowMenuRoot&&this.renderOverflowMenuItems(),this.scheduleUpdateTabOverflow()}destroy(){var e;document.removeEventListener("pointerdown",this.handleDocumentPointerDown,!0),document.removeEventListener("pointermove",this.handleResizePointerMove),document.removeEventListener("pointerup",this.handleResizePointerUp),document.removeEventListener("pointercancel",this.handleResizePointerUp),this.tabOverflowFrame!==void 0&&(cancelAnimationFrame(this.tabOverflowFrame),this.tabOverflowFrame=void 0),(e=this.tabOverflowObserver)==null||e.disconnect(),this.tabOverflowObserver=void 0,this.closeSideMenu(),this.closeOverflowMenu(),this.releaseDockMainWrapper(),this.clearHostLayoutClasses(),this.root.remove()}openPanel(e){this.setActiveTab(e),this.isPanelOpen=!0,this.applyLayoutState()}setActiveTab(e){if(this.tabs.has(e)){this.activeTabId=e;for(const t of this.tabs.values()){const o=t.id===e;t.tabButton.classList.toggle("is-active",o),t.tabButton.setAttribute("aria-selected",String(o)),t.tabButton.tabIndex=o?0:-1,t.panel.hidden=!o,o?t.panel.removeAttribute("aria-hidden"):t.panel.setAttribute("aria-hidden","true")}this.scheduleUpdateTabOverflow()}}ensureHostLayout(){getComputedStyle(this.host).position==="static"&&(this.host.style.position="relative"),this.host.classList.contains("ml-ex-ui-host-dock")||this.host.classList.add("ml-ex-ui-host-dock")}ensureDockMainWrapper(){var e;if((e=this.dockMainWrapper)!=null&&e.isConnected)return;const t=[];if(Array.from(this.host.childNodes).forEach(i=>{i instanceof HTMLElement&&i.classList.contains("ml-ex-ui-dock-panel")||t.push(i)}),t.length===0)return;const o=document.createElement("div");o.className="ml-ex-ui-dock-main",t.forEach(i=>o.appendChild(i)),this.host.appendChild(o),this.dockMainWrapper=o}releaseDockMainWrapper(){var e;if(!((e=this.dockMainWrapper)!=null&&e.isConnected)){this.dockMainWrapper=void 0;return}for(;this.dockMainWrapper.firstChild;)this.host.insertBefore(this.dockMainWrapper.firstChild,this.dockMainWrapper);this.dockMainWrapper.remove(),this.dockMainWrapper=void 0}clearHostLayoutClasses(){this.host.classList.remove("ml-ex-ui-host-dock","ml-ex-ui-host-dock-top","ml-ex-ui-host-dock-bottom","ml-ex-ui-host-dock-left","ml-ex-ui-host-dock-right")}mountToHost(){if(this.ensureDockMainWrapper(),this.root.isConnected&&this.root.remove(),this.side==="left"||this.side==="top"){this.host.insertBefore(this.root,this.host.firstChild);return}this.host.appendChild(this.root)}applyLayoutState(){this.root.dataset.side=this.side,this.root.dataset.open=String(this.isPanelOpen),this.host.classList.remove("ml-ex-ui-host-dock-top","ml-ex-ui-host-dock-bottom","ml-ex-ui-host-dock-left","ml-ex-ui-host-dock-right"),this.isPanelOpen&&this.host.classList.add(`ml-ex-ui-host-dock-${this.side}`),this.root.style.setProperty("--ml-ex-ui-dock-size",`${this.size}px`),this.scheduleUpdateTabOverflow()}setSize(e){const t=this.getMaxSize();this.size=Math.max(T,Math.min(t,e)),this.root.style.setProperty("--ml-ex-ui-dock-size",`${this.size}px`),this.scheduleUpdateTabOverflow()}getMaxSize(){return this.side==="bottom"||this.side==="top"?Math.max(T,this.host.clientHeight*G):this.isMobileHorizontalDock()?Math.max(T,this.host.clientWidth):Math.max(T,this.host.clientWidth*G)}isMobileHorizontalDock(){return this.side!=="left"&&this.side!=="right"?!1:pe()}toggleSideMenu(){if(this.sideMenuRoot){this.closeSideMenu();return}this.closeOverflowMenu(),this.openSideMenu()}openSideMenu(){this.sideMenuRoot=document.createElement("div"),this.sideMenuRoot.className="ml-ex-ui-dock-side-menu",this.sideMenuRoot.setAttribute("role","menu"),this.renderSideMenuItems();const e=this.sideMenuButton.getBoundingClientRect();this.host.appendChild(this.sideMenuRoot),this.sideMenuRoot.style.top=`${e.bottom+4}px`,this.sideMenuRoot.style.left=`${Math.max(8,e.right-160)}px`,this.syncOutsidePointerListener()}renderSideMenuItems(){this.sideMenuRoot&&(this.sideMenuRoot.replaceChildren(),[{side:"top",labelKey:"dockPanel.dockTop",icon:Q},{side:"bottom",labelKey:"dockPanel.dockBottom",icon:J},{side:"left",labelKey:"dockPanel.dockLeft",icon:ee},{side:"right",labelKey:"dockPanel.dockRight",icon:te}].forEach(e=>{const t=document.createElement("button");t.type="button",t.className="ml-ex-ui-dock-side-menu-item",t.setAttribute("role","menuitem"),e.side===this.side&&t.classList.add("is-selected"),t.appendChild(C(e.icon));const o=document.createElement("span");o.textContent=this.i18n.t(e.labelKey),t.appendChild(o),t.addEventListener("click",i=>{i.stopPropagation(),this.setSide(e.side),this.closeSideMenu()}),this.sideMenuRoot.appendChild(t)}))}closeSideMenu(){var e;(e=this.sideMenuRoot)==null||e.remove(),this.sideMenuRoot=void 0,this.syncOutsidePointerListener()}syncOutsidePointerListener(){document.removeEventListener("pointerdown",this.handleDocumentPointerDown,!0),(this.sideMenuRoot||this.overflowMenuRoot)&&document.addEventListener("pointerdown",this.handleDocumentPointerDown,!0)}scheduleUpdateTabOverflow(){this.tabOverflowFrame===void 0&&(this.tabOverflowFrame=requestAnimationFrame(()=>{this.tabOverflowFrame=void 0,this.updateTabOverflow()}))}updateTabOverflow(){const e=Array.from(this.tabs.values());if(e.length===0){this.overflowButton.hidden=!0,this.overflowTabIds=[];return}this.overflowButton.hidden=!0,e.forEach(a=>{a.tabButton.hidden=!1});const t=this.tabsWrap.clientWidth;if(t<=0)return;if(e.reduce((a,c)=>a+c.tabButton.offsetWidth,0)<=t){this.overflowTabIds=[],this.overflowButton.hidden=!0,this.overflowButton.classList.remove("is-active"),this.overflowMenuRoot&&this.closeOverflowMenu();return}const o=this.activeTabId??e[0].id,i=t-Mt,l=new Set(e.map(a=>a.id)),r=new Set,s=()=>e.filter(a=>l.has(a.id)).reduce((a,c)=>a+c.tabButton.offsetWidth,0);for(;l.size>1&&s()>i;){let a;for(let c=e.length-1;c>=0;c-=1){const d=e[c].id;if(!(d===o||!l.has(d))){a=d;break}}if(!a)break;l.delete(a),r.add(a)}if(!l.has(o))for(r.delete(o),l.add(o);l.size>1&&s()>i;){let a;for(let c=e.length-1;c>=0;c-=1){const d=e[c].id;if(!(d===o||!l.has(d))){a=d;break}}if(!a)break;l.delete(a),r.add(a)}e.forEach(a=>{a.tabButton.hidden=r.has(a.id)}),this.overflowTabIds=e.filter(a=>r.has(a.id)).map(a=>a.id),this.overflowButton.hidden=this.overflowTabIds.length===0,this.overflowButton.classList.toggle("is-active",this.overflowTabIds.includes(o)),this.overflowMenuRoot&&this.overflowTabIds.length===0?this.closeOverflowMenu():this.overflowMenuRoot&&this.renderOverflowMenuItems()}getTabLabel(e){return e.label?e.label:e.labelKey?this.i18n.t(e.labelKey):""}toggleOverflowMenu(){if(this.overflowMenuRoot){this.closeOverflowMenu();return}this.closeSideMenu(),this.openOverflowMenu()}openOverflowMenu(){if(this.overflowTabIds.length===0)return;this.overflowMenuRoot=document.createElement("div"),this.overflowMenuRoot.className="ml-ex-ui-dock-tab-overflow-menu",this.overflowMenuRoot.setAttribute("role","menu"),this.renderOverflowMenuItems();const e=this.overflowButton.getBoundingClientRect();this.host.appendChild(this.overflowMenuRoot),this.overflowMenuRoot.style.top=`${e.bottom+4}px`,this.overflowMenuRoot.style.left=`${Math.max(8,e.right-180)}px`,this.syncOutsidePointerListener()}renderOverflowMenuItems(){this.overflowMenuRoot&&(this.overflowMenuRoot.replaceChildren(),this.overflowTabIds.forEach(e=>{const t=this.tabs.get(e);if(!t)return;const o=document.createElement("button");o.type="button",o.className="ml-ex-ui-dock-tab-overflow-menu-item",o.setAttribute("role","menuitem"),e===this.activeTabId&&o.classList.add("is-selected"),o.textContent=this.getTabLabel(t),o.addEventListener("click",i=>{i.stopPropagation(),this.openPanel(e),this.closeOverflowMenu()}),this.overflowMenuRoot.appendChild(o)}))}closeOverflowMenu(){var e;(e=this.overflowMenuRoot)==null||e.remove(),this.overflowMenuRoot=void 0,this.syncOutsidePointerListener()}}const Et=Array.from({length:9},(n,e)=>e+1),Lt=Array.from({length:240},(n,e)=>e+10),Tt=Array.from({length:6},(n,e)=>e+250);class St{constructor(e,t,o){this.i18n=e,this.selectedIndex=null,O(),this.selectedIndex=this.toColorIndex(o),this.backdrop=document.createElement("div"),this.backdrop.className="ml-ex-ui-color-dialog-backdrop",this.backdrop.addEventListener("mousedown",x=>{x.target===this.backdrop&&this.finish(null)});const i=document.createElement("div");i.className="ml-ex-ui-color-dialog",i.addEventListener("mousedown",x=>x.stopPropagation());const l=document.createElement("div");l.className="ml-ex-ui-color-dialog-header";const r=document.createElement("div");r.className="ml-ex-ui-color-dialog-title",r.textContent=this.i18n.t("colorPicker.title");const s=document.createElement("button");s.type="button",s.className="ml-ex-ui-color-dialog-close",s.setAttribute("aria-label","Close"),s.textContent="×",s.addEventListener("click",()=>this.finish(null)),l.appendChild(r),l.appendChild(s),i.appendChild(l);const a=document.createElement("div");a.className="ml-ex-ui-aci-picker",a.appendChild(this.createPalette(Lt,"ml-ex-ui-aci-palette-large"));const c=document.createElement("div");c.className="ml-ex-ui-aci-small-row",c.appendChild(this.createPalette(Et,"ml-ex-ui-aci-palette-small"));const d=document.createElement("div");d.className="ml-ex-ui-aci-small-actions";const u=document.createElement("button");u.type="button",u.textContent="ByLayer",u.addEventListener("click",()=>this.selectIndex(256));const h=document.createElement("button");h.type="button",h.textContent="ByBlock",h.addEventListener("click",()=>this.selectIndex(0)),d.appendChild(u),d.appendChild(h),c.appendChild(d),a.appendChild(c),a.appendChild(this.createPalette(Tt,"ml-ex-ui-aci-palette-gray"));const b=document.createElement("div");b.className="ml-ex-ui-aci-bottom-row";const p=document.createElement("div");p.className="ml-ex-ui-aci-bottom-left";const g=document.createElement("div");g.className="ml-ex-ui-aci-info-row",this.indexLabel=document.createElement("span"),this.indexLabel.className="ml-ex-ui-aci-info-left",this.rgbLabel=document.createElement("span"),this.rgbLabel.className="ml-ex-ui-aci-info-right",g.appendChild(this.indexLabel),g.appendChild(this.rgbLabel),p.appendChild(g);const E=document.createElement("div");E.className="ml-ex-ui-aci-input-row";const H=document.createElement("span");H.textContent=this.i18n.t("colorPicker.input"),this.input=document.createElement("input"),this.input.placeholder=this.i18n.t("colorPicker.inputPlaceholder"),this.selectedIndex!=null&&(this.input.value=String(this.selectedIndex)),this.input.addEventListener("blur",()=>this.applyInput()),this.input.addEventListener("keydown",x=>{x.key==="Enter"&&this.applyInput()}),E.appendChild(H),E.appendChild(this.input),p.appendChild(E),this.previewBox=document.createElement("div"),this.previewBox.className="ml-ex-ui-aci-preview-box",b.appendChild(p),b.appendChild(this.previewBox),a.appendChild(b),i.appendChild(a);const L=document.createElement("div");L.className="ml-ex-ui-dialog-actions";const M=document.createElement("button");M.type="button",M.className="ml-ex-ui-btn",M.textContent=this.i18n.t("colorPicker.cancel"),M.addEventListener("click",()=>this.finish(null));const P=document.createElement("button");P.type="button",P.className="ml-ex-ui-btn ml-ex-ui-btn-primary",P.textContent=this.i18n.t("colorPicker.ok"),P.addEventListener("click",()=>this.finish(this.toSelectedColor())),L.appendChild(M),L.appendChild(P),i.appendChild(L),i.querySelectorAll(".ml-ex-ui-aci-cell").forEach(x=>{x.addEventListener("click",()=>{this.selectIndex(Number(x.dataset.index))})}),this.updateInfo(),this.backdrop.appendChild(i),t.appendChild(this.backdrop)}open(){return new Promise(e=>{this.resolve=e})}finish(e){var t;this.backdrop.remove(),(t=this.resolve)==null||t.call(this,e),this.resolve=void 0}selectIndex(e){this.selectedIndex=e,this.input.value=String(e),this.backdrop.querySelectorAll(".ml-ex-ui-aci-cell").forEach(t=>{t.classList.toggle("selected",Number(t.dataset.index)===e)}),this.updateInfo()}applyInput(){const e=this.parseInput(this.input.value);if(e==null){this.input.value=this.selectedIndex!=null?String(this.selectedIndex):"";return}this.selectIndex(e)}updateInfo(){if(this.selectedIndex==null){this.indexLabel.textContent=this.i18n.t("colorPicker.index"),this.rgbLabel.textContent=this.i18n.t("colorPicker.rgb"),this.previewBox.style.background="#000";return}if(this.indexLabel.textContent=`${this.i18n.t("colorPicker.index")}${this.selectedIndex}`,this.selectedIndex===0||this.selectedIndex===256){this.rgbLabel.textContent=this.i18n.t("colorPicker.rgb"),this.previewBox.style.background="#000";return}const e=new y;e.colorIndex=this.selectedIndex,this.rgbLabel.textContent=`${this.i18n.t("colorPicker.rgb")}${e.red}, ${e.green}, ${e.blue}`,this.previewBox.style.background=this.rgb(this.selectedIndex)}createPalette(e,t){const o=document.createElement("div");return o.className=t,e.forEach(i=>{const l=document.createElement("button");l.type="button",l.className="ml-ex-ui-aci-cell",l.dataset.index=String(i),l.style.background=this.rgb(i),this.selectedIndex===i&&l.classList.add("selected"),o.appendChild(l)}),o}rgb(e){const t=new y;return t.colorIndex=e,t.cssColor||"#FFFFFF"}toColorIndex(e){return e?e.isByLayer?256:e.isByBlock?0:e.isByACI&&e.colorIndex!=null?e.colorIndex:null:null}parseInput(e){const t=e.trim().toUpperCase();if(t==="BYLAYER")return 256;if(t==="BYBLOCK")return 0;if(/^\d+$/.test(t)){const i=Number(t);return i>=0&&i<=256?i:null}const o=y.fromString(t);return!o||o.isByLayer?256:o.isByBlock?0:o.isByACI&&o.colorIndex!=null?o.colorIndex:null}toSelectedColor(){if(this.selectedIndex==null)return null;if(this.selectedIndex===256){const e=new y;return e.setByLayer(),e}if(this.selectedIndex===0){const e=new y;return e.setByBlock(),e}return new y(ge.ByACI,this.selectedIndex)}}class Ot{constructor(e){if(this.nameSortOrder="none",this.handleDocumentActivated=()=>{this.bindToActiveDocument(),this.renderRows()},this.handleLayersChanged=()=>{this.renderRows()},this.editor=e.editor,this.i18n=e.i18n,this.host=e.host,this.showHeader=e.showHeader??!1,O(),this.element=document.createElement("div"),this.element.className="ml-ex-ui-layer-list",this.showHeader){const p=document.createElement("div");p.className="ml-ex-ui-layer-manager-header";const g=document.createElement("span");this.titleEl=g,g.textContent=e.i18n.t("layerManager.title"),p.appendChild(g),this.element.appendChild(p)}const t=document.createElement("div");t.className="ml-ex-ui-layer-table-wrap";const o=document.createElement("table");o.className="ml-ex-ui-layer-table";const i=document.createElement("thead"),l=document.createElement("tr"),r=document.createElement("th");this.nameHeaderEl=r,r.className="ml-ex-ui-layer-name-header is-sortable",r.setAttribute("role","columnheader"),r.setAttribute("aria-sort","none");const s=document.createElement("button");s.type="button",s.className="ml-ex-ui-layer-name-sort";const a=document.createElement("span");this.nameHeaderLabelEl=a,a.textContent=e.i18n.t("layerManager.name");const c=document.createElement("span");this.nameSortIndicatorEl=c,c.className="ml-ex-ui-layer-sort-indicator",c.setAttribute("aria-hidden","true"),s.appendChild(a),s.appendChild(c),s.addEventListener("click",()=>{this.cycleNameSortOrder()}),r.appendChild(s),this.updateNameSortHeader();const d=document.createElement("th");d.className="center";const u=document.createElement("div");u.className="ml-ex-ui-layer-header-on";const h=document.createElement("span");this.onLabelEl=h,h.textContent=e.i18n.t("layerManager.on"),this.masterCheckbox=document.createElement("input"),this.masterCheckbox.type="checkbox",this.masterCheckbox.addEventListener("change",()=>{const p=this.activeLayerStore;p&&(this.masterCheckbox.checked?p.setAllLayersOn():p.setAllLayersOffExceptCurrent())}),u.appendChild(h),u.appendChild(this.masterCheckbox),d.appendChild(u);const b=document.createElement("th");b.className="center",this.colorHeaderEl=b,b.textContent=e.i18n.t("layerManager.color"),l.appendChild(r),l.appendChild(d),l.appendChild(b),i.appendChild(l),this.tbody=document.createElement("tbody"),o.appendChild(i),o.appendChild(this.tbody),t.appendChild(o),this.element.appendChild(t),this.editor.events.documentActivated.addEventListener(this.handleDocumentActivated),this.bindToActiveDocument(),this.renderRows()}get activeLayerStore(){var e;return(e=this.editor.curDocument)==null?void 0:e.layerStore}bindToActiveDocument(){this.subscribedLayerStore&&this.subscribedLayerStore.events.changed.removeEventListener(this.handleLayersChanged),this.subscribedLayerStore=this.activeLayerStore,this.subscribedLayerStore&&this.subscribedLayerStore.events.changed.addEventListener(this.handleLayersChanged)}refreshLocale(){this.titleEl&&(this.titleEl.textContent=this.i18n.t("layerManager.title")),this.nameHeaderLabelEl.textContent=this.i18n.t("layerManager.name"),this.onLabelEl.textContent=this.i18n.t("layerManager.on"),this.colorHeaderEl.textContent=this.i18n.t("layerManager.color"),this.updateNameSortHeader()}cycleNameSortOrder(){this.nameSortOrder==="none"?this.nameSortOrder="asc":this.nameSortOrder==="asc"?this.nameSortOrder="desc":this.nameSortOrder="none",this.updateNameSortHeader(),this.renderRows()}updateNameSortHeader(){var e;const t=this.nameSortOrder==="asc"?"layerManager.sortByNameDesc":this.nameSortOrder==="desc"?"layerManager.sortByNameNone":"layerManager.sortByNameAsc",o=this.i18n.t(t);this.nameHeaderEl.title=o,(e=this.nameHeaderEl.querySelector("button"))==null||e.setAttribute("aria-label",o),this.nameHeaderEl.setAttribute("aria-sort",this.nameSortOrder==="asc"?"ascending":this.nameSortOrder==="desc"?"descending":"none"),this.nameHeaderEl.classList.toggle("is-sorted-asc",this.nameSortOrder==="asc"),this.nameHeaderEl.classList.toggle("is-sorted-desc",this.nameSortOrder==="desc"),this.nameSortIndicatorEl.textContent=this.nameSortOrder==="asc"?"▲":this.nameSortOrder==="desc"?"▼":""}getSortedLayers(e){if(this.nameSortOrder==="none")return e;const t=this.nameSortOrder==="asc"?1:-1;return[...e].sort((o,i)=>t*o.name.localeCompare(i.name,void 0,{numeric:!0,sensitivity:"base"}))}destroy(){this.editor.events.documentActivated.removeEventListener(this.handleDocumentActivated),this.subscribedLayerStore&&this.subscribedLayerStore.events.changed.removeEventListener(this.handleLayersChanged)}renderRows(){const e=this.activeLayerStore;if(this.tbody.replaceChildren(),!e){this.masterCheckbox.checked=!1,this.masterCheckbox.indeterminate=!1;return}const t=this.getSortedLayers(e.getLayers()),o=e.getCurrentLayerName();t.forEach(r=>{this.tbody.appendChild(this.createRow(r,o))});const i=t.length>0&&t.every(r=>r.isOn),l=t.some(r=>r.isOn);this.masterCheckbox.checked=i,this.masterCheckbox.indeterminate=l&&!i}createRow(e,t){const o=document.createElement("tr");o.addEventListener("dblclick",()=>{var d;(d=m.instance.curView)!=null&&d.zoomToFitLayer(e.name)&&this.showToast(this.i18n.t("layerManager.zoomToLayer",{layer:e.name}))});const i=document.createElement("td"),l=document.createElement("span");if(l.className="ml-ex-ui-layer-name",l.textContent=e.name,e.name===t){const d=document.createElement("span");d.className="ml-ex-ui-layer-current-marker",d.textContent="*",d.title=this.i18n.t("layerManager.currentLayer"),d.setAttribute("aria-hidden","true"),l.appendChild(d)}i.appendChild(l);const r=document.createElement("td");r.className="center";const s=document.createElement("input");s.type="checkbox",s.checked=e.isOn,s.addEventListener("change",()=>{var d;(d=this.activeLayerStore)==null||d.setLayerOn(e.name,s.checked)}),r.appendChild(s);const a=document.createElement("td");a.className="center";const c=document.createElement("span");return c.className="ml-ex-ui-layer-color",c.style.background=e.cssColor,c.addEventListener("click",async()=>{var d;const u=y.fromString(e.color),h=await new St(this.i18n,this.host,u??void 0).open();h&&((d=this.activeLayerStore)==null||d.setLayerColor(e.name,h))}),a.appendChild(c),o.appendChild(i),o.appendChild(r),o.appendChild(a),o}showToast(e){const t=document.createElement("div");t.className="ml-ex-ui-toast",t.textContent=e,document.body.appendChild(t),window.setTimeout(()=>t.remove(),1500)}}class Bt{constructor(e,t,o,i){this.i18n=e,this.themeHost=i,this.handleDocumentClick=l=>{l.target instanceof Node&&(this.root.contains(l.target)||this.close())},this.root=document.createElement("div"),this.root.className="ml-ex-ui-dropdown",this.root.setAttribute("role","menu"),t.forEach(l=>{const r=document.createElement("button");r.type="button",r.className="ml-ex-ui-dropdown-item",r.setAttribute("role","menuitem"),l.icon&&r.appendChild(C(l.icon));const s=document.createElement("span");s.textContent=l.label?this.i18n.t(l.label):l.id,r.appendChild(s),r.addEventListener("click",a=>{var c;a.stopPropagation(),(c=this.onSelect)==null||c.call(this,l),this.close()}),this.root.appendChild(r)}),this.themeHost.appendChild(this.root),this.positionNear(o),document.addEventListener("mousedown",this.handleDocumentClick,!0)}setOnSelect(e){this.onSelect=e}setOnClose(e){this.onClose=e}close(){var e;document.removeEventListener("mousedown",this.handleDocumentClick,!0),this.root.remove(),(e=this.onClose)==null||e.call(this)}positionNear(e){const t=e.getBoundingClientRect(),o=this.root.getBoundingClientRect();let i=t.bottom+4,l=t.left;i+o.height>window.innerHeight-8&&(i=t.top-o.height-4),l+o.width>window.innerWidth-8&&(l=window.innerWidth-o.width-8),this.root.style.top=`${Math.max(8,i)}px`,this.root.style.left=`${Math.max(8,l)}px`}}class It{constructor(e){this.options=e,this.isDisabled=!1,this.openMode=k.Read,this.hasDocument=!1,this.selectedChildByParent=new Map,this.visible=!0,this.handleDocumentActivated=()=>{var t;this.hasDocument=!!m.instance.curDocument,this.isDisabled=!1,this.syncRootClasses(),this.openMode=((t=m.instance.curDocument)==null?void 0:t.openMode)??k.Read,this.renderButtons()},this.handleDocumentToBeOpened=()=>{this.isDisabled=!0,this.syncRootClasses()},O(),this.mountHost=e.host,this.themeHost=e.themeHost??e.host,this.edgeOffset=e.edgeOffset??8,this.items=e.items,this.collapsed=!!e.collapsible&&!!e.defaultCollapsed,this.seedSelectedChildren(e.items),this.ensureMountHostLayout(),this.root=document.createElement("div"),this.syncRootClasses(),this.root.setAttribute("role","toolbar"),this.mountHost.appendChild(this.root),this.setupResizeObserver(),m.instance.events.documentActivated.addEventListener(this.handleDocumentActivated),m.instance.events.documentToBeOpened.addEventListener(this.handleDocumentToBeOpened),this.handleDocumentActivated()}updateItems(e){this.items=e,this.seedSelectedChildren(e),this.renderButtons()}refresh(){var e;this.openMode=((e=m.instance.curDocument)==null?void 0:e.openMode)??k.Read,this.renderButtons()}setPlacement(e){this.options.placement!==e&&(this.options.placement=e,this.selectedChildByParent.set("toolbar-placement",`placement-${e}`),this.syncRootClasses(),this.renderButtons())}getEdgeOffset(){return this.edgeOffset}setEdgeOffset(e){this.edgeOffset=Math.max(0,e),this.scheduleSyncPosition()}reparentTo(e){var t;this.mountHost!==e&&((t=this.resizeObserver)==null||t.disconnect(),this.root.remove(),this.mountHost=e,this.ensureMountHostLayout(),this.mountHost.appendChild(this.root),this.setupResizeObserver(),this.scheduleSyncPosition())}setSelectedChild(e,t){this.selectedChildByParent.set(e,t)}get placement(){return this.options.placement}get isCollapsed(){return this.collapsed}get isVisible(){return this.visible}setVisible(e){var t,o,i;this.visible!==e&&(this.visible=e,this.root.hidden=!e,e||((t=this.openDropdown)==null||t.close(),this.openDropdown=void 0,(i=(o=this.options).onCollapse)==null||i.call(o)))}getLayerButtonAnchor(){return this.options.collapsible&&this.collapsed&&this.setCollapsed(!1),this.root.querySelector('[data-toolbar-item-id="layer"]')??void 0}setCollapsed(e){var t,o,i;!this.options.collapsible||this.collapsed===e||(this.collapsed=e,e&&((t=this.openDropdown)==null||t.close(),this.openDropdown=void 0,(i=(o=this.options).onCollapse)==null||i.call(o)),this.syncRootClasses(),this.syncCollapseToggleButton(),this.scheduleSyncPosition())}destroy(){var e,t;this.layoutFrame!==void 0&&(cancelAnimationFrame(this.layoutFrame),this.layoutFrame=void 0),(e=this.resizeObserver)==null||e.disconnect(),this.resizeObserver=void 0,(t=this.openDropdown)==null||t.close(),m.instance.events.documentActivated.removeEventListener(this.handleDocumentActivated),m.instance.events.documentToBeOpened.removeEventListener(this.handleDocumentToBeOpened),this.root.remove()}getOrientationClass(){return this.options.placement==="left"||this.options.placement==="right"?"vertical":"horizontal"}syncRootClasses(){const e=["ml-ex-ui-toolbar",`is-${this.getOrientationClass()}`,`is-${this.options.placement}`];this.collapsed&&e.push("is-collapsed"),this.isDisabled&&e.push("is-disabled"),this.root.className=e.join(" ")}toggleCollapsed(){this.setCollapsed(!this.collapsed)}getCollapseToggleIcon(){return this.options.placement==="top"||this.options.placement==="bottom"?this.collapsed?Je:et:this.collapsed?Qe:Xe}syncCollapseToggleButton(e){const t=e??this.root.querySelector('[data-toolbar-item-id="toolbar-collapse"]');if(!t)return;const o=this.collapsed?"toolbar.expand":"toolbar.collapse";t.replaceChildren(C(this.getCollapseToggleIcon())),t.title=this.options.i18n.t(o),t.setAttribute("aria-label",t.title),t.setAttribute("aria-expanded",String(!this.collapsed))}appendCollapseToggle(){if(!this.options.collapsible)return;const e=document.createElement("div");e.className="ml-ex-ui-toolbar-separator",e.setAttribute("role","separator"),this.root.appendChild(e);const t=document.createElement("button");t.type="button",t.className="ml-ex-ui-toolbar-btn ml-ex-ui-toolbar-collapse-btn",t.dataset.toolbarItemId="toolbar-collapse",this.syncCollapseToggleButton(t),t.addEventListener("click",o=>{o.stopPropagation(),this.toggleCollapsed()}),this.root.appendChild(t)}renderButtons(){var e;(e=this.openDropdown)==null||e.close(),this.openDropdown=void 0,this.root.replaceChildren(),D(this.items,this.openMode).forEach(t=>{var o;if(f(t)){const s=document.createElement("div");s.className="ml-ex-ui-toolbar-separator",s.setAttribute("role","separator"),t.id&&(s.dataset.toolbarItemId=t.id),this.root.appendChild(s);return}const i=bt(t,this.selectedChildByParent.get(t.id)),l=document.createElement("button");if(l.type="button",l.className="ml-ex-ui-toolbar-btn",l.title=i.label?this.options.i18n.t(i.label):i.id,l.setAttribute("aria-label",l.title),l.dataset.toolbarItemId=i.id,(o=i.children)!=null&&o.length&&l.classList.add("has-children"),i.icon)l.appendChild(C(i.icon));else if(i.label){const s=document.createElement("span");s.textContent=this.options.i18n.t(i.label),s.style.fontSize="11px",s.style.padding="0 4px",l.appendChild(s)}const r=gt(i)&&(this.isDisabled||!this.hasDocument)||ft(i);l.disabled=r,l.addEventListener("click",s=>{var a,c;if(s.stopPropagation(),!l.disabled){if((a=i.children)!=null&&a.length){const d=D(i.children,this.openMode);if(d.length===0)return;(c=this.openDropdown)==null||c.close();const u=new Bt(this.options.i18n,d,l,this.themeHost);u.setOnSelect(h=>{t.childIcon==="selected"&&this.selectedChildByParent.set(t.id,h.id),h.action?h.action():h.command&&this.options.onCommand(h.command),(t.childIcon==="selected"||t.toggle)&&this.renderButtons()}),u.setOnClose(()=>{this.openDropdown===u&&(this.openDropdown=void 0)}),this.openDropdown=u;return}i.anchorAction?i.anchorAction(l):i.action?i.action():i.command&&this.options.onCommand(i.command),t.toggle&&window.setTimeout(()=>this.renderButtons(),0)}}),this.root.appendChild(l)}),this.appendCollapseToggle(),this.scheduleSyncPosition()}ensureMountHostLayout(){getComputedStyle(this.mountHost).position==="static"&&(this.mountHost.style.position="relative"),this.mountHost.classList.add("ml-ex-ui-toolbar-host")}setupResizeObserver(){var e;(e=this.resizeObserver)==null||e.disconnect(),this.resizeObserver=new ResizeObserver(()=>{this.scheduleSyncPosition()}),this.resizeObserver.observe(this.mountHost)}scheduleSyncPosition(){this.layoutFrame===void 0&&(this.layoutFrame=requestAnimationFrame(()=>{this.layoutFrame=void 0,this.syncPosition()}))}syncPosition(){if(!this.root.isConnected||this.root.hidden)return;const e=this.edgeOffset,t=this.mountHost.clientWidth,o=this.mountHost.clientHeight;if(t<=0||o<=0)return;this.root.style.top="",this.root.style.bottom="",this.root.style.left="",this.root.style.right="",this.root.style.transform="",this.root.style.maxWidth="",this.root.style.maxHeight="";const i=this.root.offsetWidth,l=this.root.offsetHeight,r=this.options.placement;if(r==="top"||r==="bottom"){const d=Math.max(e,t-i-e),u=(t-i)/2,h=Math.min(d,Math.max(e,u));this.root.style.left=`${h}px`,this.root.style.maxWidth=`${Math.max(0,t-e*2)}px`,r==="top"?this.root.style.top=`${e}px`:this.root.style.bottom=`${e}px`;return}const s=Math.max(e,o-l-e),a=(o-l)/2,c=Math.min(s,Math.max(e,a));this.root.style.top=`${c}px`,this.root.style.maxHeight=`${Math.max(0,o-e*2)}px`,r==="left"?this.root.style.left=`${e}px`:this.root.style.right=`${e}px`}seedSelectedChildren(e){for(const t of e)f(t)||t.childIcon==="selected"&&t.selectedChildId&&this.selectedChildByParent.set(t.id,t.selectedChildId)}}const w="layers";class ce{constructor(e={}){this.options=e,this.name=ae,this.version=ye.version,this.description="Framework-agnostic toolbar and layer manager UI",this.layerUiControllerHolder=new ke,this.baseToolbarItems=[],this.toolbarItemsInput="default",this.hasLayerToolbarItem=!1,this.dockPanelExplicitlyEnabled=!1,this.toolbarPlacement="right",this.toolbarCollapsible=!1,this.toolbarEdgeOffset=8,this.registeredCommands=[],this.handleLocaleChanged=()=>{var t,o,i;(t=this.layerListView)==null||t.refreshLocale(),(o=this.dockPanel)==null||o.refreshLocale(),(i=this.toolbar)==null||i.refresh()},this.handleDocumentActivatedForDock=()=>{var t;this.hasLayerToolbarItem&&this.mountLayerDockUi(),this.tryUpgradeDockMountTarget(),(t=this.dockPanel)==null||t.ensureMounted(),this.tryUpgradeToolbarMountTarget()}}addDockPanelTab(e){return!e.labelKey&&!e.label||(this.ensureDockReady(),!this.dockPanel)||!this.dockPanel.addTab(e)?!1:(this.dockPanel.open(e.id),!0)}isDockPanelOpen(){var e;return((e=this.dockPanel)==null?void 0:e.isOpen)??!1}hasDockPanelTab(e){var t;return((t=this.dockPanel)==null?void 0:t.hasTab(e))??!1}toggleDockPanelTab(e){var t;return!((t=this.dockPanel)!=null&&t.hasTab(e))||(this.ensureDockReady(),!this.dockPanel)?!1:(this.dockPanel.toggle(e),!0)}setDockPanelOpen(e){return e?(this.ensureDockReady(),this.dockPanel?(this.dockPanel.open(),!0):(console.warn("[SimpleUiPlugin] setDockPanelOpen skipped: dock panel is unavailable."),!1)):(this.dockPanel&&this.dockPanel.close(),!0)}getDockPanelSide(){var e;return(e=this.dockPanel)==null?void 0:e.getSide()}getDockPanelSize(){var e;return(e=this.dockPanel)==null?void 0:e.getSize()}setDockPanelSize(e){return this.ensureDockReady(),this.dockPanel?(this.dockPanel.setPanelSize(e),!0):(console.warn("[SimpleUiPlugin] setDockPanelSize skipped: dock panel is unavailable."),!1)}getToolbarItems(){return this.toolbarItemsInput}setToolbarItems(e,t){if(!this.toolbar)return;this.toolbarItemsInput=e;const o=this.resolveBaseToolbarItems(e);this.baseToolbarItems=t?oe(o,t):o,this.syncLayerToolbarItem(),this.renderToolbarItems()}getToolbarPlacement(){return this.toolbarPlacement}setToolbarPlacement(e){return this.toolbar?(this.applyToolbarPlacement(e),!0):(console.warn("[SimpleUiPlugin] setToolbarPlacement skipped: toolbar is unavailable."),!1)}isToolbarVisible(){var e;return((e=this.toolbar)==null?void 0:e.isVisible)??!1}setToolbarVisible(e){var t;return this.toolbar?(this.toolbar.setVisible(e),e||(t=this.dockPanel)==null||t.close(),!0):(console.warn("[SimpleUiPlugin] setToolbarVisible skipped: toolbar is unavailable."),!1)}isToolbarCollapsed(){var e;return((e=this.toolbar)==null?void 0:e.isCollapsed)??!1}setToolbarCollapsed(e){return this.toolbar?this.toolbarCollapsible?(this.toolbar.setCollapsed(e),!0):(console.warn("[SimpleUiPlugin] setToolbarCollapsed skipped: toolbar is not collapsible."),!1):(console.warn("[SimpleUiPlugin] setToolbarCollapsed skipped: toolbar is unavailable."),!1)}getToolbarEdgeOffset(){var e;return((e=this.toolbar)==null?void 0:e.getEdgeOffset())??this.toolbarEdgeOffset}setToolbarEdgeOffset(e){return this.toolbar?(this.toolbarEdgeOffset=Math.max(0,e),this.toolbar.setEdgeOffset(this.toolbarEdgeOffset),!0):(console.warn("[SimpleUiPlugin] setToolbarEdgeOffset skipped: toolbar is unavailable."),!1)}onLoad(e,t){var o,i,l;se(),this.commandManager=t;const r=ot(this.options),s=r.host??((o=m.instance.curView)==null?void 0:o.container)??document.body;this.hostEl=s,this.dockPanelMountTargetOption=(i=this.options.dockPanel)==null?void 0:i.mountTarget,this.toolbarMountTargetOption=(l=this.options.toolbar)==null?void 0:l.mountTarget,this.toolbarPlacement=r.toolbar.placement??"right",this.toolbarCollapsible=r.toolbar.collapsible??!1,this.toolbarEdgeOffset=r.toolbar.edgeOffset??8,this.dockPanelExplicitlyEnabled=r.dockPanel.enabled===!0,this.dockPanelDefaults={defaultOpen:r.dockPanel.defaultOpen??!1,defaultSide:r.dockPanel.defaultSide??"left",defaultHeight:r.dockPanel.defaultHeight??240,defaultWidth:r.dockPanel.defaultWidth??280},this.themeSync=new kt(s,()=>{var c;return(c=this.toolbar)==null?void 0:c.refresh()}),this.themeSync.start(),this.i18n=new de,v.events.localeChanged.addEventListener(this.handleLocaleChanged),m.instance.events.documentActivated.addEventListener(this.handleDocumentActivatedForDock);const a=r.toolbar.enabled;if(this.toolbarItemsInput=r.toolbar.items??"default",this.baseToolbarItems=a?Z(r.toolbar,this.getToolbarContext()):[],this.hasLayerToolbarItem=I(this.baseToolbarItems,"layer"),r.shouldCreateDockPanel&&this.ensureDockPanel(),this.hasLayerToolbarItem&&(this.mountLayerDockUi(),this.registerLayerCommand(t)),a){const c=this.getToolbarMountEl()??s;this.toolbarMountEl=c,this.toolbar=new It({host:c,themeHost:s,placement:this.toolbarPlacement,edgeOffset:this.toolbarEdgeOffset,items:this.baseToolbarItems,i18n:this.i18n,collapsible:r.toolbar.collapsible,defaultCollapsed:r.toolbar.defaultCollapsed,onCollapse:()=>{var d;(d=this.dockPanel)==null||d.close()},onCommand:d=>{m.instance.sendStringToExecute(d)}})}}getToolbarMountEl(){if(this.hostEl)return F(this.hostEl,this.toolbarMountTargetOption)}tryUpgradeToolbarMountTarget(){if(this.toolbarMountTargetOption||!this.hostEl||!this.toolbar)return;const e=F(this.hostEl);e===this.toolbarMountEl||e===this.hostEl||this.toolbarMountEl===this.hostEl&&(this.toolbar.reparentTo(e),this.toolbarMountEl=e)}getToolbarContext(){return{getTheme:()=>{var e;return((e=this.themeSync)==null?void 0:e.getTheme())??"dark"},setTheme:e=>{var t;return(t=this.themeSync)==null?void 0:t.setTheme(e)},getLocale:()=>v.currentLocale,toggleLocale:()=>this.toggleLocale(),getPlacement:()=>this.toolbarPlacement,setPlacement:e=>{this.applyToolbarPlacement(e)}}}resolveBaseToolbarItems(e){return Z({items:e,appendItems:void 0},this.getToolbarContext())}renderToolbarItems(){var e;(e=this.toolbar)==null||e.updateItems(this.baseToolbarItems)}syncLayerToolbarItem(){const e=this.hasLayerToolbarItem,t=I(this.baseToolbarItems,"layer");this.hasLayerToolbarItem=t,t&&!e?(this.ensureLayerCommandRegistered(),this.mountLayerDockUi()):!t&&e&&(this.teardownLayerUi(),this.unregisterLayerCommand())}unregisterLayerCommand(){if(!this.commandManager)return;const e=N.SYSTEMT_COMMAND_GROUP_NAME,t=this.registeredCommands.findIndex(o=>o.name==="layer");t!==-1&&(this.commandManager.removeCmd(e,"layer"),this.registeredCommands.splice(t,1))}ensureLayerCommandRegistered(){this.commandManager&&(this.registeredCommands.some(e=>e.name==="layer")||this.registerLayerCommand(this.commandManager))}registerLayerCommand(e){const t=N.SYSTEMT_COMMAND_GROUP_NAME;e.addCommand(t,"layer","layer",this.createLayerCommand()),this.registeredCommands.push({group:t,name:"layer"})}createLayerCommand(){return new Ce({prepare:()=>this.prepareLayerDockForCommand(),toggle:()=>this.layerUiControllerHolder.toggleFromCommand()})}prepareLayerDockForCommand(){this.mountLayerDockUi(),this.tryUpgradeDockMountTarget()}ensureDockReady(){if(!this.dockPanel){this.prepareDockPanel();return}this.hasLayerToolbarItem&&!this.dockPanel.hasTab(w)&&this.mountLayerDockUi(),this.tryUpgradeDockMountTarget(),this.dockPanel.ensureMounted()}prepareDockPanel(){this.hasLayerToolbarItem?this.mountLayerDockUi():this.ensureDockPanel(),this.tryUpgradeDockMountTarget()}ensureDockPanel(){const e=this.getDockMountEl();!e||!this.i18n||!this.dockPanelDefaults||this.dockPanel||(this.dockPanel=new Pt({host:e,i18n:this.i18n,defaultSide:this.dockPanelDefaults.defaultSide,defaultOpen:this.dockPanelDefaults.defaultOpen,defaultHeight:this.dockPanelDefaults.defaultHeight,defaultWidth:this.dockPanelDefaults.defaultWidth}))}getDockMountEl(){if(this.hostEl)return W(this.hostEl,this.dockPanelMountTargetOption)}tryUpgradeDockMountTarget(){if(this.dockPanelMountTargetOption||!this.hostEl||!this.dockPanel)return;const e=W(this.hostEl),t=this.dockPanel.getMountHost();t!==e&&(t!==this.hostEl||e===this.hostEl||(this.dockPanel.reparentTo(e),this.refreshLayerDockController()))}refreshLayerDockController(){var e,t;(e=this.dockPanel)!=null&&e.hasTab(w)&&((t=this.layerDockController)==null||t.destroy(),this.layerDockController=new V(this.dockPanel,w),this.layerUiControllerHolder.current=this.layerDockController)}mountLayerDockUi(){if(!(!this.hostEl||!this.i18n||(this.ensureDockPanel(),!this.dockPanel))){if(this.dockPanel.hasTab(w)){this.refreshLayerDockController();return}if(this.layerListView=new Ot({editor:m.instance,i18n:this.i18n,host:this.hostEl,showHeader:!1}),!this.dockPanel.addTab({id:w,labelKey:"dockPanel.tab.layers",content:this.layerListView.element})){this.layerListView.destroy(),this.layerListView=void 0;return}this.layerDockController=new V(this.dockPanel,w),this.layerUiControllerHolder.current=this.layerDockController}}teardownLayerUi(){var e,t,o,i;(e=this.dockPanel)==null||e.close(),(t=this.dockPanel)==null||t.removeTab(w),(o=this.layerListView)==null||o.destroy(),this.layerListView=void 0,(i=this.layerDockController)==null||i.destroy(),this.layerDockController=void 0,this.layerUiControllerHolder.current=void 0,this.dockPanel&&!this.dockPanelExplicitlyEnabled&&!this.dockPanel.hasTabs&&(this.dockPanel.destroy(),this.dockPanel=void 0)}applyToolbarPlacement(e){var t;this.toolbarPlacement=e,(t=this.toolbar)==null||t.setPlacement(e)}onUnload(e,t){var o,i,l;v.events.localeChanged.removeEventListener(this.handleLocaleChanged),m.instance.events.documentActivated.removeEventListener(this.handleDocumentActivatedForDock);for(const r of this.registeredCommands)t.removeCmd(r.group,r.name);this.registeredCommands=[],this.teardownLayerUi(),(o=this.toolbar)==null||o.destroy(),(i=this.dockPanel)==null||i.destroy(),this.toolbar=void 0,this.toolbarMountEl=void 0,this.toolbarMountTargetOption=void 0,this.dockPanel=void 0,this.hostEl=void 0,this.dockPanelMountTargetOption=void 0,this.baseToolbarItems=[],this.toolbarItemsInput="default",this.hasLayerToolbarItem=!1,this.commandManager=void 0,this.i18n=void 0,(l=this.themeSync)==null||l.stop(),this.themeSync=void 0,Ct()}toggleLocale(){const e=v.currentLocale==="en"?"zh":"en";v.setCurrentLocale(e)}}function zt(n={}){return new ce(n)}const Dt=Object.freeze(Object.defineProperty({__proto__:null,AcApLayerStore:xe,AcApSimpleUiPlugin:ce,AcExI18n:de,SIMPLE_UI_PLUGIN_NAME:ae,createDefaultToolbarPresetMap:re,createSimpleUiPlugin:zt,createToolbarLayoutSwitcher:tt,createToolbarSeparator:dt,prependToolbarLayoutSwitcher:oe,registerSimpleUiI18n:se,registerSimpleUiPlugin:ve,toolbarPreset:ct},Symbol.toStringTag,{value:"Module"}));export{dt as I,tt as O,ct as S,ve as e,ae as l};
