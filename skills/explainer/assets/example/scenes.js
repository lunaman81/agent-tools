const SCENES = [
// 01 From mailbox to sorting center
S => { const on = S.on; let o = head(1, 'From mailbox to sorting center');
  o += G(on(0), box(60, 240, 240, 120, {title: 'Mailbox', sub: 'on the corner', col: K.teal}), 'The corner mailbox. The pickup time is printed on it.');
  const p = [[300, 300], [470, 300]];
  o += line(p, on(1), K.teal);
  if (on(1) >= 1) o += packet(S, p, S.c(1) + .6, K.amber);
  o += G(on(1), pill(310, 250, 150, 34, '5 p.m. pickup', K.amber, {size: 17}), 'A carrier collects everything at the printed time.');
  o += G(on(1), box(470, 220, 300, 160, {title: 'Sorting center', sub: 'one per region', col: K.lilac}), 'All mail from the region goes to one sorting center.');
  o += G(on(2), box(840, 240, 300, 120, {title: 'Zip code read', sub: 'under a second', col: K.mint}) + line([[770, 300], [840, 300]], 1, K.mint), 'A machine reads the zip code and picks the truck.');
  return o; },
// 02 From sorting center to your door
S => { const on = S.on; let o = head(2, 'From sorting center to your door');
  o += G(on(0), box(60, 220, 260, 120, {title: 'Sorting center', col: K.lilac}), 'Where the letter was sorted.');
  o += line([[320, 280], [470, 280]], on(0), K.teal);
  o += G(on(0), box(470, 220, 260, 120, {title: 'Local office', sub: 'overnight truck', col: K.teal}), 'Trucks run overnight to every local post office.');
  o += line([[730, 280], [880, 280]], on(1), K.mint);
  o += G(on(1), box(880, 220, 260, 120, {title: 'Your door', sub: 'in route order', col: K.mint}), 'Your carrier sorts letters into route order, then delivers.');
  o += G(on(2), pill(60, 420, 1080, 40, 'Still open: posted after pickup means it leaves the next day', K.amber, {size: 18, a: 'start'}), 'Letters posted after the pickup time wait in the box overnight.');
  return o; },
];
