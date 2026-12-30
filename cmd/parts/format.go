package main

import (
	"bytes"
	"fmt"
	"os"
	"path/filepath"

	"github.com/vdavid/prius-v-model/internal/partslist"
)

func runFormat(files []string) error {
	if len(files) == 0 {
		files, _ = filepath.Glob("parts/*.json")
	}
	for _, file := range files {
		data, err := os.ReadFile(file)
		if err != nil {
			return err
		}
		laid, err := partslist.Format(data, partslist.LineWidth)
		if err != nil {
			return fmt.Errorf("%s: %w", file, err)
		}
		if bytes.Equal(data, laid) {
			continue
		}
		if err := os.WriteFile(file, laid, 0o644); err != nil {
			return err
		}
		fmt.Println(file)
	}
	return nil
}
