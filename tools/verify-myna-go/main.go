// Verify the Myna prepared-line formula with pure Go ONNX inference.
package main

import (
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"image/png"
	"log"
	"math"
	"os"
	"path/filepath"
	"strings"

	onnx "github.com/CathalByrneGit/goonnx"
)

type artifact struct{ Path, SHA256 string }

func read(path string) []byte {
	b, err := os.ReadFile(path)
	if err != nil {
		log.Fatal(err)
	}
	return b
}
func decode(b []byte, dst any) {
	if err := json.Unmarshal(b, dst); err != nil {
		log.Fatal(err)
	}
}
func main() {
	if len(os.Args) != 5 {
		log.Fatal("usage: verify-myna FORMULA MODEL_CACHE INK_PNG EXPECTED_JSON")
	}
	var formula struct {
		Pipeline  string
		Artifacts map[string]artifact
	}
	decode(read(os.Args[1]), &formula)
	if formula.Pipeline != "myna-greedy-ink-v1" {
		log.Fatal("unsupported pipeline")
	}
	get := func(role string) []byte {
		a := formula.Artifacts[role]
		b := read(filepath.Join(os.Args[2], a.SHA256+filepath.Ext(a.Path)))
		if fmt.Sprintf("%x", sha256.Sum256(b)) != a.SHA256 {
			log.Fatal("artifact checksum mismatch")
		}
		return b
	}
	var config struct{ Vocab json.RawMessage }
	decode(get("config"), &config)
	var vocab struct {
		Chars []string
		Blank int64
	}
	if len(config.Vocab) > 0 && config.Vocab[0] == '"' {
		var raw string
		decode(config.Vocab, &raw)
		config.Vocab = []byte(raw)
	}
	decode(config.Vocab, &vocab)
	f, err := os.Open(os.Args[3])
	if err != nil {
		log.Fatal(err)
	}
	defer f.Close()
	img, err := png.Decode(f)
	if err != nil {
		log.Fatal(err)
	}
	box := img.Bounds()
	w := box.Dx()
	if box.Dy() != 32 || w < 8 || w > 4096 {
		log.Fatal("invalid prepared crop size")
	}
	stride := (w + 7) / 8 * 8
	ink := make([]float32, 32*stride)
	for y := 0; y < 32; y++ {
		for x := 0; x < w; x++ {
			r, g, b, a := img.At(box.Min.X+x, box.Min.Y+y).RGBA()
			if r != g || r != b || a != 65535 {
				log.Fatal("expected opaque grayscale ink")
			}
			ink[y*stride+x] = float32(r) / 65535
		}
	}
	net, err := onnx.Load(get("network"))
	if err != nil {
		log.Fatal(err)
	}
	o, err := net.Run(map[string]*onnx.Tensor{
		"x":      onnx.FromFloats(ink, 1, 1, 32, stride),
		"widths": onnx.FromInts([]int64{int64(w)}, 1),
	})
	if err != nil {
		log.Fatal(err)
	}
	var text strings.Builder
	var total float64
	count := 0
	ids := o["ids"].I
	for i, id := range ids[:min(int(o["lengths"].I[0]), len(ids))] {
		if id == vocab.Blank || (i > 0 && id == ids[i-1]) {
			continue
		}
		if id > 0 && id <= int64(len(vocab.Chars)) {
			text.WriteString(vocab.Chars[id-1])
		}
		total += float64(o["conf"].F[i])
		count++
	}
	score := 0.0
	if count > 0 {
		score = total / float64(count)
	}
	var expected struct {
		Text       string
		Confidence float64
	}
	decode(read(os.Args[4]), &expected)
	if text.String() != expected.Text || math.Abs(score-expected.Confidence) > 1e-5 {
		log.Fatalf("got %q confidence %.9f", text.String(), score)
	}
	fmt.Printf("%q confidence %.9f\n", text.String(), score)
}
