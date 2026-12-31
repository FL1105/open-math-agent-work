/* For each graph6 line on stdin (extra leading fields allowed; graph6 is the last field), append
   the smallest number of edges in a cut with at least 2 vertices on each side ("nontrivial cut"),
   and the smallest cut separating two cycles ("cyclic cut"; -1 if none). Brute force, n <= 30. */
#include <stdio.h>
#include <string.h>
int n, m, ea[128], eb[128];
int main(void) {
  static char line[8192];
  while (fgets(line, sizeof line, stdin)) {
    int len = strlen(line); while (len && (line[len-1]=='\n'||line[len-1]==' ')) line[--len] = 0;
    if (!len) continue;
    char *g = strrchr(line, ' '); g = g ? g + 1 : line;
    n = g[0] - 63; m = 0; int p = 1, bit = 5;
    for (int j = 1; j < n; j++) for (int i = 0; i < j; i++) {
      int x = (g[p] - 63) >> bit & 1; if (--bit < 0) { bit = 5; p++; }
      if (x) { ea[m] = i; eb[m] = j; m++; } }
    int best = 99, bestc = 99;
    unsigned long lim = 1UL << (n - 1);          /* vertex n-1 always outside S */
    for (unsigned long S = 1; S < lim; S++) {
      int c = __builtin_popcountl(S);
      if (c < 2 || n - c < 2) continue;
      int cut = 0, eS = 0;
      for (int e = 0; e < m; e++) { int a = S >> ea[e] & 1, b = S >> eb[e] & 1; cut += a ^ b; eS += a & b; }
      if (cut < best) best = cut;
      int eT = m - cut - eS;
      if (eS >= c && eT >= n - c && cut < bestc) bestc = cut;   /* both sides contain a cycle */
    }
    printf("%s nontrivial_cut %d cyclic_cut %d\n", line, best, bestc == 99 ? -1 : bestc);
  }
  return 0;
}
