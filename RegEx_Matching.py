#
import sys

#def isMatch(s, p):
#    return s in p


# Get arguments from command line
#if len(sys.argv) == 3:
#    s = sys.argv[1]
#    p = sys.argv[2]
#    if '.' in p and '*' in p:
#        p = p.replace('.', s[p.index('.')])
#        if p.index('*') == 0:
#            p = p.replace('*', s[0:len(s) - len(p) + 1])
#        else:
#            p = p.replace('*', s[p.index('*'):len(s) - len(p) + 2])
#    elif '.' in p:
#        p = p.replace('.', s[p.index('.')])
#    elif '*' in p:
#        if p.index('*') == 0:
#            p = p.replace('*', s[0:len(s) - len(p) + 1])
#        else:
#            p = p.replace('*', s[p.index('*'):len(s) - len(p) + 2])
#    print(f"isMatch('{s}', '{p}') = {result}")
#else:
#    print("Usage: python RegEx Matching.py <string> <pattern>")

def isMatch(s: str, p: str) -> bool:
    @cache
    def dfs(i, j):
        if j >= n:
            return i ==m
        if j + 1 < n and p[j + 1] == '*':
            return dfs(i, j + 2) or (
                i < m and (s[i] == p[j] or p[j] == '.') and dfs(i + 1, j)
            )
        return i < m and (s[i] == p[j] or p[j] == '.') and dfs(i + 1, j + 1)
    m, n = len(s), len(p)
    return dfs(0, 0)


s = sys.argv[1]
p = sys.argv[2]
return isMatch(s, p)