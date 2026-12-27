// Original vector illustrations. All coordinates and fills live with the boards.
const art = {}
art.A = `<svg viewBox="0 0 460 300">
  <defs>
    <linearGradient id="slab"><stop stop-color="#32dbc1"/><stop offset="1" stop-color="#07988e"/></linearGradient>
    <linearGradient id="sheet" x2="1" y2="1"><stop stop-color="#fff"/><stop offset="1" stop-color="#eafff7"/></linearGradient>
    <pattern id="points" width="16" height="16" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#479b91" opacity=".42"/></pattern>
  </defs>
  <path fill="url(#points)" d="M0 90h430v156H0z"/>
  <g fill="none" stroke="#64b9a9" stroke-width="1.2">
    <path d="m10 153 178-89 250 119-178 91Z" stroke-dasharray="4 5"/>
    <path d="M60 88h20m-10-10v20m277 125h20m-10-10v20M409 84h12m-6-6v12"/>
  </g>
  <g transform="matrix(1 .46 -1 .5 197 105)" stroke="#077d73" stroke-width="1.4">
    <rect y="10" width="195" height="138" rx="13" fill="#007a71"/>
    <rect width="195" height="138" rx="13" fill="url(#slab)"/>
    <rect x="-30" y="-30" width="195" height="138" rx="13" fill="#b6f8e8" opacity=".85"/>
    <g transform="translate(-64 -64)">
      <rect y="4" width="195" height="138" rx="13" fill="#8be3d3"/>
      <rect width="195" height="138" rx="13" fill="url(#sheet)"/>
      <path d="M22 35V19h19m110 0h20v16m0 65v18h-20M42 118H22v-18" stroke="#00897d" stroke-width="3" fill="none"/>
      <path d="M42 45h76" stroke="#16403f" stroke-width="6" stroke-linecap="round"/>
      <path d="M42 62h106M42 77h91M42 92h52" stroke="#94c6bd" stroke-width="4" stroke-linecap="round"/>
      <path d="M-18 69h230" stroke="#0dd7bc" stroke-width="13" opacity=".2"/>
      <path d="M-18 69h230" stroke="#0dc7aa" stroke-width="2.8"/>
    </g>
  </g>
  <g transform="translate(356 96)">
    <circle r="38" fill="#006b61"/><circle cy="-5" r="38" fill="#00a78e" stroke="#fff" stroke-width="2"/>
    <path d="M-16-5l11 11 21-23" fill="none" stroke="white" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/>
  </g>
</svg>`
const pencil=`<g stroke="#54442e" stroke-width="1.8" stroke-linejoin="round">
  <path d="M0 0h157l32 11-32 11H0Z" fill="#ffd994"/>
  <path d="M157 0q-9 4 0 8-10 3 0 7-7 3 0 7H16V0Z" fill="#f4bc4e"/>
  <path d="M16 8h140m0 7H16" opacity=".6"/>
  <path d="M175 6v10l14-5Z" fill="#43362a"/><path d="M18 0H4q-8 11 0 22h14" fill="#d9785b"/>
  <path d="M16 0h10v22H16Z" fill="#c8c4ad"/>
</g>`
art.B=`<svg viewBox="0 0 460 300">
  <g transform="translate(117 28) scale(.94) rotate(11 124 123)" stroke="#534c3a" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
    <rect x="5" y="41" width="228" height="204" rx="6" fill="#614a30" opacity=".14" stroke="none"/>
    <rect x="0" y="36" width="227" height="202" rx="6" fill="#9c4535"/>
    <rect x="-4" y="30" width="227" height="203" rx="6" fill="#fffbec"/>
    <path d="M-2 228h223" stroke-width="1"/>
    <rect x="-6" y="23" width="227" height="201" rx="6" fill="#fffdf4"/>
    ${Array.from({length:9},(_,i)=>`<path d="M-5 ${68+i*17}h225" stroke="#a8bab9" stroke-width=".85"/>`).join('')}
    <path d="M22 24v199" stroke="#d8917c" stroke-width="1.1"/>
    ${Array.from({length:10},(_,i)=>`<g transform="translate(${14+i*21} 38)"><circle r="4" fill="#71634e"/><path d="M0 0c-9-10-5-39 2-28q4 5 3 11" stroke-width="3" fill="none"/></g>`).join('')}
    <path d="M48 163 47 85l103 78Z M57 163v-10H47" fill="#f9d46c55"/>
    <text x="62" y="197" font-family="Liberation Serif" font-size="25" font-style="italic" fill="#534c3a" stroke="none">a² + b² = c²</text>
    <path d="M53 205q53-6 129-3m-54-110 11 11 29-37" stroke="#c2533b" stroke-width="3.4" fill="none"/>
  </g>
  <g transform="translate(402 77) rotate(119)">${pencil}</g>
  <g stroke="#a54b36" stroke-width="2.5" fill="none" stroke-linecap="round">
    <path d="M25 90q32-27 71 2l-21-1m21 1-11-19M84 194l-14 5m21 8-9 13m21-7 1 12"/>
    <path d="M369 35l3 11 11-5-8 9 9 8-12-3-4 11-1-11-13-1 11-6Z" fill="#f6ce76"/>
  </g>
</svg>`
function sky(id) {
  return `<svg viewBox="0 0 460 300">
  <defs>
    <radialGradient id="halo${id}"><stop stop-color="#927aff" stop-opacity=".46"/><stop offset="1" stop-color="#7567cf" stop-opacity="0"/></radialGradient>
    <linearGradient id="moon${id}" x2=".55" y2="1"><stop stop-color="#fbfaff"/><stop offset="1" stop-color="#aa9aff"/></linearGradient>
  </defs>
  <circle cx="256" cy="141" r="148" fill="url(#halo${id})"/>
  <g transform="rotate(-18 246 144)" stroke="#b0a5ff" fill="none">
    <ellipse cx="246" cy="144" rx="206" ry="53" opacity=".36"/>
    <ellipse cx="246" cy="144" rx="174" ry="36" opacity=".52"/>
    <circle cx="246" cy="144" r="105" stroke-dasharray="2 7" opacity=".7"/>
    <circle cx="405" cy="129" r="6" fill="#d8d2ff"/>
    <circle cx="93" cy="169" r="9" fill="#aa9bff"/>
  </g>
  <path d="M252 63a80 80 0 1 0 78 102 70 70 0 0 1-78-102Z" fill="url(#moon${id})"/>
  <g fill="#dcd6ff">
    ${[[80,105,7],[130,78,4],[291,109,16],[327,79,7],[388,182,9],[170,240,6],[368,229,4],[111,145,2],[315,247,2],[235,31,3],[164,94,2],[266,143,3],[80,197,2],[356,127,2],[294,52,2],[216,257,2],[421,65,3]].map(([x,y,s])=>`<path transform="translate(${x} ${y}) scale(${s/10})" d="M0-12Q1-1 10 0 1 1 0 12-1 1-10 0-1-1 0-12Z"/>`).join('')}
  </g>
</svg>`
}
art.C=sky('large')
function bird(id) {
  return `<svg viewBox="0 0 460 300">
    <defs>
      <linearGradient id="body${id}" x2=".4" y2="1"><stop stop-color="#fffefa"/><stop offset=".64" stop-color="#fff9ec"/><stop offset="1" stop-color="#ffe2c8"/></linearGradient>
      <linearGradient id="cap${id}" x2=".4" y2="1"><stop stop-color="#ff9454"/><stop offset="1" stop-color="#f1532d"/></linearGradient>
    </defs>
    <g stroke-linecap="round" stroke-linejoin="round">
      <path d="M104 103q-16-10-27-10m30-6-18-22m28 8-7-22" fill="none" stroke="#f67235" stroke-width="7"/>
      <path d="M359 172q19-23 43-19-4 22-31 33 26-10 32 5-11 17-46 14" fill="#fffcf5" stroke="#ecb390" stroke-width="3"/>
      <path d="M238 240q-37 41-42 17-1-14 29-30m93-2q39 6 32 23-6 13-41-1" fill="#ff9435" stroke="#e47126" stroke-width="3"/>
      <path d="M153 157C134 39 293 16 329 115q7 28 27 52c33 44-28 90-96 89-77-1-122-40-107-99Z" fill="url(#body${id})" stroke="#e9ac81" stroke-width="3"/>
      <path d="M158 166q86 39 180-17l8 18q-73 60-188 24Z" fill="#49aca4"/>
      <path d="M331 155q27-28 68-28l-13 14 25 10q-41-3-77 19Z" fill="#248f89"/>
      <g transform="rotate(-13 222 90)">
        <path d="M155 86C163 5 303 3 303 98c-36-16-104-24-148-12" fill="url(#cap${id})"/>
        <path d="M231 26q-34 13-38 54" stroke="#ef582b" fill="none" stroke-width="3"/>
        <ellipse cx="231" cy="26" rx="12" ry="6" fill="#f35a28"/>
        <path d="M249 90q-109-28-144 1-15 16 44 15 47-18 100-16" fill="#ed5027"/>
        <path d="M234 52h16m-8-8v16" stroke="#fff2ac" stroke-width="7"/>
      </g>
      <g fill="#402927"><ellipse cx="180" cy="124" rx="6.8" ry="10"/><ellipse cx="245" cy="117" rx="6.8" ry="10"/></g>
      <path d="M199 133q8-16 21-1-8 15-21 1" stroke="#ec8620" stroke-width="3" fill="#ffc532"/>
      <g fill="#ffafa0"><ellipse cx="167" cy="145" rx="11" ry="6"/><ellipse cx="264" cy="137" rx="13" ry="7"/></g>
      <g transform="translate(288 147) rotate(161) scale(1.25)">${pencil}</g>
      <path d="M288 172q-69 38-19 49 39 2 53-36" stroke-width="3" stroke="#e9ac81" fill="url(#body${id})"/>
      <path d="M63 238q-45 18-36-2 9-19 37-18m-5 27-28 11" stroke="#f46e39" stroke-width="3" fill="none"/>
      <path d="M374 42q3 25 25 27-21 3-25 25-3-21-24-25 22-4 24-27M125 230q3 16 16 17-13 3-16 18-3-15-17-18 15-3 17-17" fill="#ffb723"/>
    </g>
  </svg>`
}
art.D=bird('large')
document.querySelectorAll('[data-art]').forEach(el=>{
  el.innerHTML={A:art.A,B:art.B,C:sky('small'),D:bird('small')}[variantKey()]
})
function variantKey(){return document.body.dataset.version}
