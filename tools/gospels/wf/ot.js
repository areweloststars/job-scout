export const meta = {
  name: 'ot-books',
  description: '구약 남은 책의 원고를 나누어 쓰고, 다른 눈으로 히브리어와 견주어 살핀다(args.items에 책과 장)',
  phases: [{ title: '쓰기' }, { title: '살피기' }],
}
const DONE = { type: 'object', properties: { chapters: { type: 'array', items: { type: 'integer' } }, errors_left: { type: 'integer' }, doubts: { type: 'array', items: { type: 'object', properties: { v: { type: 'string' }, note: { type: 'string' } }, required: ['v', 'note'] } } }, required: ['chapters', 'errors_left', 'doubts'] }
const FIXED = { type: 'object', properties: { chapters: { type: 'array', items: { type: 'integer' } }, errors_left: { type: 'integer' }, fixes: { type: 'array', items: { type: 'object', properties: { v: { type: 'string' }, was: { type: 'string' }, now: { type: 'string' }, why: { type: 'string' } }, required: ['v', 'was', 'now', 'why'] } }, advice: { type: 'string' } }, required: ['chapters', 'errors_left', 'fixes', 'advice'] }
const head = `한국어 성경 읽기 앱의 구약 원고를 만든다. 저장소는 /home/user/job-scout 이고, 모든 명령은 그 폴더에서 한다.
먼저 docs/OT-GUIDE.md 를 끝까지 읽고 그대로 따른다(다른 문서는 읽을 필요가 없다).`
// 짧은 책 여럿을 한 사람에게 맡길 때는 books:[{id,name,chs}, …]
const B = x => x.books || [x], what = x => B(x).map(b => `${b.name}(${b.id}) ${b.chs.join(', ')}장`).join(', '), ids = x => B(x).map(b => b.id).join('·')
const cmd = (t, x) => B(x).map(b => `python3 tools/gospels/${t} ${b.id} ${b.chs.join(' ')}`).join('  와  ')
const span = x => B(x).map(b => `${b.name} ${b.chs[0]}–${b.chs[b.chs.length - 1]}장`).join(', ')
const write = x => `${head}
맡은 것: ${what(x)}. 장마다 content/${x.books ? '<책>' : x.id}/src/NN.txt 한 파일(두 자리 수, 시편 119편처럼 백이 넘으면 세 자리).${x.note ? '\n이 책에서 살필 것: ' + x.note : ''}
일하는 차례:
1. ${cmd('draft.py show', x)}  로 본문(개역한글과 히브리어)을 본다. 출력이 30KB를 넘으면 파일로 돌리지 말고 두세 장씩 나누어 본다.${x.par ? `
   이 장들은 앞서 쓴 책과 같은 이야기가 많다. ${cmd('parallel.py', x)}  로 히브리어가 거의 같은 앞 책의 절과 그 쉬운 번역을 함께 본다(괄호의 수가 1에 가까울수록 같다). 히브리어가 같은 말은 앞 책과 같은 우리말로 쓰고, 다른 곳만 다르게 쓴다. 앞 책 번역이 틀렸다고 보이면 doubts에 적는다(앞 책은 고치지 않는다).` : ''}
2. Write로 원고를 쓴다. 한 번에 두세 장의 파일을 함께 써서 오가는 횟수를 줄인다.
3. ${cmd('draft.py', x)}  로 엮고 살펴, ‘!’가 0이 될 때까지 고친다. ‘?’는 하나씩 보고 참말로 틀린 것만 고친다.
4. 끝으로 쉬운 번역을 머릿속으로 처음부터 한 번 읽어, 빠진 말·어색한 우리말·이름과 수의 어긋남이 있으면 고친다.
번역이 이 일의 중심이다. 히브리어의 뜻을 하나도 빠뜨리지 않으면서, 성경을 처음 듣는 사람도 한 번에 알아듣는 우리말로 옮긴다. git 명령은 쓰지 않는다. 다른 책과 맡지 않은 장의 파일은 건드리지 않는다. 사용자에게 묻지 않는다.
돌려줄 것: 쓴 장, 남은 ‘!’의 수, 뜻이 갈려 확신이 없는 절(있을 때만, 짧게).`
const check = x => `${head}
너는 다른 사람이 쓴 원고를 처음 보는 눈으로 살펴 고치는 사람이다. 맡은 것: ${what(x)}.${x.note ? '\n이 책에서 살필 것: ' + x.note : ''}
1. python3 tools/gospels/draft.py review ${x.books ? '<책>' : x.id} <장>  으로 절마다 히브리어·개역한글·쉬운 번역을 나란히 보고, 그 아래 요점과 장면도 본다. 출력이 30KB를 넘지 않게 한두 장씩, 여러 장을 한 번에 나란히 불러도 된다.
2. 절마다 히브리어와 견주어 찾을 것: 빠지거나 보탠 말, 뒤바뀐 주어·목적어·때, 이름과 수, 개역한글과 다른 사람 이름, ‘여호와’와 ‘주님’의 쓰임, 말하는 사람과 따옴표, 말투(높임말·반말)가 한 사람의 말 안에서 흔들리는 곳, 소리 내어 읽으면 걸리거나 처음 듣는 사람이 잘못 알아들을 우리말, 규칙 글의 낱말표와 다른 낱말.
3. 요점(d, fun, plot, mission, me)에서 찾을 것: 본문에 없는 일이나 지어낸 속마음, 해석·교훈, 틀린 사실이나 수, 히브리어 낱말의 틀린 뜻이나 소리, 믿지 않는 사람이 답할 수 없는 물음, 풀이 없이 쓰인 어려운 말, 어색한 문장. 장면에서 찾을 것: 본문에 없는 소리, 폭력·죽음에 붙은 소리, 본문과 다른 감각 줄.${x.par ? ` 이 장들은 앞서 쓴 책과 같은 이야기가 많으니 ${cmd('parallel.py', x)}  도 보아, 히브리어가 같은 말이 앞 책과 다른 우리말로 되어 있으면 앞 책에 맞춘다(앞 책이 틀렸으면 advice에 적는다).` : ''}
4. 틀린 곳만 content/${x.books ? '<책>' : x.id}/src/NN.txt 에서 Edit로 고친다(한 파일에 고칠 곳이 많으면 한 번에 여러 Edit를 함께 부른다). 맞는 문장을 취향으로 바꾸지 않는다. 뜻이 갈리는 곳은 개역한글과 가까운 쪽이면 그대로 둔다. 요점에 ‘pic’ 줄(그림 찾을 낱말)이 없으면 규칙 글대로 한 줄씩 넣는다(고친 것에 적지 않아도 된다).
5. ${cmd('draft.py', x)}  를 돌려 ‘!’가 0인지 본다. git 명령은 쓰지 않는다. 다른 파일은 건드리지 않는다. 사용자에게 묻지 않는다.
돌려줄 것: 살핀 장, 남은 ‘!’의 수, 고친 것(절, 앞, 뒤, 까닭을 짧게), 그리고 advice에는 이 책의 다른 장을 쓰는 사람이 되풀이하기 쉬운 잘못이 있으면 한두 문장(없으면 빈 글).`
const wr = x => agent(write(x), { label: `쓰기 ${span(x)}`, phase: '쓰기', schema: DONE, effort: x.effort || 'medium' })
const ck = x => agent(check(x), { label: `살피기 ${span(x)}`, phase: '살피기', schema: FIXED, effort: x.effort || 'high' })
// kind: write(쓰기만) · check(살피기만) · both(쓴 뒤 곧 다른 눈으로 살피기. cnote는 살피는 사람에게만, 쓴 사람이 망설인 절은 저절로 넘긴다)
const both = async x => {
  const w = await wr(x)
  if (!w) return null
  const d = w.doubts.map(y => `${y.v} ${y.note}`).join(' / ')
  const c = await ck({ ...x, note: [x.note, x.cnote, d && '쓴 사람이 망설인 절(맞는지 보고 정한다): ' + d].filter(Boolean).join('\n') })
  return { w, c }
}
const run = x => x.kind === 'check' ? ck(x) : x.kind === 'both' ? both(x) : wr(x)
return await parallel(args.items.map(x => () => run(x).then(r => ({ kind: x.kind, id: ids(x), chs: B(x).map(b => b.chs).flat(), r }))))
