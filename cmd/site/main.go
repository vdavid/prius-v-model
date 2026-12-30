// Command site prints what the web app needs of why/ as JSON, with the same reader as `go run ./cmd/parts why`. It stays apart from
// cmd/parts because that one brings the catalog's database along, which takes a minute to compile on a fresh machine.
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"
	"path/filepath"

	"github.com/vdavid/prius-v-model/internal/why"
)

func main() {
	root := flag.String("root", ".", "the repo's root")
	flag.Parse()
	book, problems := why.Load(filepath.Join(*root, "why"))
	if len(problems) > 0 {
		fmt.Fprintln(os.Stderr, "why/ can't be read:", problems[0])
		os.Exit(1)
	}
	if err := json.NewEncoder(os.Stdout).Encode(book.Reasons); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
