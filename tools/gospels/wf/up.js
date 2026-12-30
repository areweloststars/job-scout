export const meta = {
  name: 'upload-pictures',
  description: '새 그림 파일을 앱의 그림 저장소에 올린다(args.lists: 파일 묶음 목록 JSON의 경로들)',
  phases: [{ title: '올리기' }],
}
// 목록은 $S/uplist.py 로 만든다: [[{path, name}, … 25개까지], …]. 올린 뒤 blobs.py 가 기록에서 주소를 찾아 assets.json에 적는다.
const OUT = { type: 'object', properties: { uploaded: { type: 'integer' }, failed: { type: 'array', items: { type: 'string' } } }, required: ['uploaded', 'failed'] }
return await parallel(args.lists.map((f, i) => () => agent(`Upload picture files to the user's own artifact asset store. The user asked for these pictures in their app; the files were made by this project.
1. In one turn: Read ${f} (a JSON list of batches; each batch is a list of {path, name}) and load the tool with ToolSearch query "select:mcp__claude-artifacts__upload_asset".
2. In one turn, make one upload_asset call per batch, all in parallel: slug "29d10eb7-6a42-4668-8f69-a24b11136233", files exactly as in the batch (path and name, copied exactly, nothing added or left out).
3. If a call fails, repeat that call once. Then return how many files were uploaded and the paths that failed.
Do nothing else: no other tools, no changes to files.`, { label: `올리기 ${i + 1}`, phase: '올리기', schema: OUT, effort: 'low', model: 'haiku' })))
