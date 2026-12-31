/* Read graph6 cubic graphs on stdin; print those that are NOT 3-edge-colourable. */
#include <stdio.h>
#include <string.h>
#define MAXN 64
int n, m, ea[MAXN*2], eb[MAXN*2], col[MAXN*2], vc[MAXN]; /* vc[v]: bitmask of colours used at v */
int order[MAXN*2];
static int rec(int k) {
  if (k == m) return 1;
  int e = order[k], a = ea[e], b = eb[e];
  int free = 7 & ~(vc[a] | vc[b]);
  for (int c = 0; c < 3; c++) if (free >> c & 1) {
    if (k == 0 && c) break;                       /* symmetry: first edge gets colour 0 */
    vc[a] |= 1 << c; vc[b] |= 1 << c; col[e] = c;
    if (rec(k + 1)) return 1;
    vc[a] &= ~(1 << c); vc[b] &= ~(1 << c);
  }
  return 0;
}
int main(void) {
  static char line[4096];
  while (fgets(line, sizeof line, stdin)) {
    int len = strlen(line); while (len && (line[len-1] == '\n' || line[len-1] == '\r')) line[--len] = 0;
    if (!len || line[0] == '>') continue;
    n = line[0] - 63; m = 0;
    int k = 0, p = 1, bit = 5;
    for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) {
      int x = (line[p] - 63) >> bit & 1;
      if (--bit < 0) { bit = 5; p++; }
      if (x) { ea[m] = i; eb[m] = j; m++; }
      k++;
    }
    /* BFS edge order so constraints propagate early */
    int seen[MAXN*2] = {0}, qv[MAXN], vis[MAXN] = {0}, h = 0, t = 0, o = 0;
    qv[t++] = 0; vis[0] = 1;
    while (h < t) { int v = qv[h++];
      for (int e = 0; e < m; e++) if (!seen[e] && (ea[e] == v || eb[e] == v)) {
        seen[e] = 1; order[o++] = e; int w = ea[e] == v ? eb[e] : ea[e];
        if (!vis[w]) { vis[w] = 1; qv[t++] = w; } } }
    for (int e = 0; e < m; e++) if (!seen[e]) order[o++] = e;
    memset(vc, 0, sizeof vc);
    if (!rec(0)) puts(line);
  }
  return 0;
}
