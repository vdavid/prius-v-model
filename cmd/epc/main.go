// Command epc asks toyotaepc.com's connector about single parts of this car, and keeps each answer in private/epc/.
package main

import (
	"crypto/sha256"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"strings"
	"time"
)

const usage = `Usage, from the repo's root: go run ./cmd/epc [-fresh] "which rear caliper does this car have, and what holds it?"

It knows this car by its chassis number, so an answer is about this very car. Ask about the parts you're modeling, in
one question for a whole assembly. Never walk through all sections: the site's terms forbid bulk downloads.
The same question is answered from private/epc/. -fresh asks again.
`

// The connector has no command of its own, so Claude Code calls it. These rules hold for every question.
const rules = `Answer with the toyotaepc connector, for the car with chassis number %s.
Rules: only read. Buy, upgrade, add, or change nothing. At most eight calls, and only about the parts in the question: no walk through the catalog's sections. The repair manual is locked, so don't open it.
For each part give: number, the catalog's name, its position code, quantity, from and to month, and every Note word for word. If a position has several numbers, list them all and say which fits this car by its options, or that it stays open. Never add numbers, sizes, or torques from memory. No introduction.

Question: %s`

var notWord = regexp.MustCompile(`[^a-z0-9]+`)

// fileName is readable, and differs for questions that start the same.
func fileName(question string) string {
	slug := strings.Trim(notWord.ReplaceAllString(strings.ToLower(question), "-"), "-")
	if len(slug) > 50 {
		slug = strings.Trim(slug[:50], "-")
	}
	return fmt.Sprintf("%s-%x.md", slug, sha256.Sum256([]byte(question)))[:len(slug)+7] + ".md"
}

func chassisNumber(path string) (string, error) {
	data, err := os.ReadFile(path)
	if err != nil {
		return "", err
	}
	var car struct {
		Identity struct {
			ChassisNumber string `json:"chassis_number"`
		} `json:"identity"`
	}
	if err := json.Unmarshal(data, &car); err != nil {
		return "", err
	}
	if car.Identity.ChassisNumber == "" {
		return "", errors.New("no identity.chassis_number in " + path)
	}
	return car.Identity.ChassisNumber, nil
}

func run() error {
	fresh := flag.Bool("fresh", false, "ask again, even if the answer is on disk")
	flag.Usage = func() { fmt.Fprint(os.Stderr, usage) }
	flag.Parse()
	question := strings.Join(strings.Fields(strings.Join(flag.Args(), " ")), " ")
	if question == "" {
		flag.Usage()
		os.Exit(2)
	}
	path := filepath.Join("private", "epc", fileName(question))
	if data, err := os.ReadFile(path); err == nil && !*fresh {
		fmt.Printf("%s\n(from %s)\n", data, path)
		return nil
	}
	car, err := chassisNumber(filepath.Join("private", "car.json"))
	if err != nil {
		return err
	}
	cmd := exec.Command("claude", "-p", fmt.Sprintf(rules, car, question),
		"--allowedTools", "mcp__toyotaepc", "--model", "opus", "--effort", "low", "--max-turns", "12")
	cmd.Stderr = os.Stderr
	answer, err := cmd.Output()
	if err != nil {
		return fmt.Errorf("claude: %w\n%s", err, answer)
	}
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	text := fmt.Sprintf("# %s\n\nAsked %s.\n\n%s\n", question, time.Now().Format(time.DateOnly), strings.TrimSpace(string(answer)))
	if err := os.WriteFile(path, []byte(text), 0o644); err != nil {
		return err
	}
	fmt.Printf("%s\n(kept in %s)\n", text, path)
	return nil
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, "epc:", err)
		os.Exit(1)
	}
}
