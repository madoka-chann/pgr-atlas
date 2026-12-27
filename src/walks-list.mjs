// 首页那张卡片轮换哪几处，见 walks.mjs。地图、检查脚本和拍图脚本也读这一份，所以单独放。
// 加一处：这里加一行，再跑 node scripts/test-browser.mjs --looks 拍 looks/in-编号.webp。
// 编号（网址 #in- 后面那段）、名字、在哪张地图。这几处对所有人开放：没读到的也轮换，点了直接进去（map.mjs 的 visit），Alan 定的。npm run check 会和地点数据核对
export const WALKS = [
  ['kowloon', '九龙', 'map'], ['babylonia', '空中花园', 'orbit'], ['morningstar-park-old', '映画晨星', 'map'], ['huaiwu', '怀梧山', 'lost'],
  ['atlantis', '亚特兰蒂斯', 'map'], ['constanze-gallery', '塞万提斯的艺术馆', 'lost'], ['caribbean-d', '加勒比海D区', 'map'], ['epirus-grassland', '埃庇罗斯草原', 'lost'],
];
