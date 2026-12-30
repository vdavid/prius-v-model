package main

import (
	"regexp"
	"strings"
)

// allowed reads robots.txt the way RFC 9309 says: the group for us, or else the one for everyone, the longest matching
// rule wins, and Allow wins a tie. internal/catalog is stricter on purpose (it reads a whole site); this reads one document.
func allowed(robots, path string) bool {
	groups := map[string][][2]string{}
	var agents []string
	inRules := false
	for line := range strings.Lines(robots) {
		line, _, _ = strings.Cut(line, "#")
		key, value, ok := strings.Cut(line, ":")
		if !ok {
			continue
		}
		key, value = strings.ToLower(strings.TrimSpace(key)), strings.TrimSpace(value)
		switch key {
		case "user-agent":
			if inRules {
				agents, inRules = nil, false
			}
			agents = append(agents, strings.ToLower(value))
		case "allow", "disallow":
			inRules = true
			for _, agent := range agents {
				groups[agent] = append(groups[agent], [2]string{key, value})
			}
		case "content-signal":
			if strings.Contains(strings.ReplaceAll(strings.ToLower(value), " ", ""), "ai-input=no") {
				for _, agent := range agents {
					groups[agent] = append(groups[agent], [2]string{"disallow", "/"})
				}
			}
		}
	}
	rules, ours := groups["claude-user"]
	if !ours {
		rules = groups["*"]
	}
	best, verdict := -1, true
	for _, rule := range rules {
		if rule[1] == "" || !matches(rule[1], path) {
			continue
		}
		if n := len(rule[1]); n > best || n == best && rule[0] == "allow" {
			best, verdict = n, rule[0] == "allow"
		}
	}
	return verdict
}

func matches(rule, path string) bool {
	rule, end := strings.CutSuffix(rule, "$")
	pattern := "^" + strings.ReplaceAll(regexp.QuoteMeta(rule), `\*`, ".*")
	if end {
		pattern += "$"
	}
	return regexp.MustCompile(pattern).MatchString(path)
}
