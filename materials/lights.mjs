/**
 * Two places to show the car in, as code: about 5 KB, no picture to download, and sharp reflections at any size.
 *
 *   const { environment, sun, sky } = light(THREE, renderer, 'studio');
 *   scene.environment = environment; scene.add(sun, sun.target);   // and `scene.add(sky)` to see the place itself
 *   renderer.toneMapping = THREE.NeutralToneMapping;               // keeps colors as they are; ACES shifts orange and fades
 *
 * `studio` is neutral: only grays, so that colors can be judged. `outdoor` is a bright day with thin clouds, on asphalt
 * between trees and houses. Neither is a photo of a place.
 */
const PLACES = {
	studio: {
		sun: { color: '#ffffff', strength: 0.75, from: [0.55, 1, 0.5] },
		ground: '#b9bbbd',
		glsl: /* glsl */ `
			// A softbox: a rectangle around the direction c, w and h wide, with soft edges.
			float softbox(vec3 d, vec3 c, float w, float h, float edge) {
				vec3 z = normalize(c), x = normalize(cross(vec3(0.0, 1.0, 0.001), z)), y = cross(z, x);
				float front = dot(d, z);
				if (front <= 0.0) return 0.0;
				vec2 p = abs(vec2(dot(d, x), dot(d, y)) / front) - vec2(w, h);
				return smoothstep(edge, 0.0, max(p.x, p.y));
			}
			vec3 radiance(vec3 d) {
				float wall = mix(0.2, 0.34, smoothstep(-0.05, 0.9, d.y));
				float floor_ = mix(0.24, 0.42, smoothstep(0.0, -0.8, d.y));
				float l = mix(floor_, wall, smoothstep(-0.03, 0.03, d.y));
				l += 4.6 * softbox(d, vec3(0.35, 1.0, 0.3), 0.62, 0.42, 0.10);
				l += 3.2 * softbox(d, vec3(1.0, 0.42, 0.35), 0.16, 0.55, 0.05);
				l += 2.2 * softbox(d, vec3(-1.0, 0.38, 0.55), 0.34, 0.5, 0.08);
				l += 2.6 * softbox(d, vec3(-0.45, 0.5, -1.0), 0.6, 0.12, 0.05);
				// Black flags beside the lights give metal its dark edges.
				l *= 1.0 - 0.75 * softbox(d, vec3(1.0, 0.3, 1.0), 0.13, 1.1, 0.10);
				l *= 1.0 - 0.7 * softbox(d, vec3(-1.0, 0.2, -0.3), 0.16, 1.1, 0.12);
				// So that a gray of 0.18 shows as 0.18, outdoors too.
				return vec3(0.68 * l);
			}`
	},
	outdoor: {
		sun: { color: '#fff1dc', strength: 3.0, from: [0.6, 0.85, 0.45] },
		ground: '#6e6d6b',
		glsl: /* glsl */ `
			float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
			float noise(vec2 p) {
				vec2 i = floor(p), f = fract(p);
				f = f * f * (3.0 - 2.0 * f);
				return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
			}
			float layers(vec2 p) { return 0.5 * noise(p) + 0.27 * noise(p * 2.1 + 7.0) + 0.15 * noise(p * 4.3 + 3.0) + 0.08 * noise(p * 9.0); }
			// The same, with detail down to a leaf: black paint and glass show it sharply.
			float fine(vec2 p) { return 0.42 * noise(p) + 0.25 * noise(p * 2.1 + 7.0) + 0.15 * noise(p * 4.3 + 3.0) + 0.09 * noise(p * 9.1 + 1.0) + 0.05 * noise(p * 19.0 + 5.0) + 0.04 * noise(p * 41.0); }
			vec3 radiance(vec3 d) {
				vec3 toSun = normalize(vec3(0.6, 0.85, 0.45));
				if (d.y < 0.0) {
					// Asphalt, seen from 1 m above.
					vec2 at = d.xz / max(-d.y, 0.02);
					return vec3(0.30, 0.295, 0.285) * (0.8 + 0.4 * layers(at * 0.7)) * mix(0.55, 1.0, smoothstep(0.0, 0.25, -d.y));
				}
				float up = d.y;
				vec3 sky = mix(vec3(0.98, 1.04, 1.12), vec3(0.30, 0.47, 0.82), pow(up, 0.55));
				float cloud = smoothstep(0.46, 0.66, fine(d.xz / (up + 0.18) * 1.3 + 4.0)) * smoothstep(0.02, 0.2, up);
				sky = mix(sky, vec3(1.9, 1.88, 1.85), 0.75 * cloud);
				float near = max(dot(d, toSun), 0.0);
				sky += vec3(1.0, 0.92, 0.78) * (1.2 * pow(near, 12.0) + 14.0 * pow(near, 220.0));
				// The skyline goes around once: trees, with houses between.
				float round_ = atan(d.x, d.z) * 9.0;
				float trees = 0.06 + 0.13 * layers(vec2(round_, 1.0)) + 0.03 * noise(vec2(round_ * 6.0, 5.0)) + 0.02 * (fine(vec2(round_ * 9.0, up * 90.0)) - 0.5);
				float block_ = floor(round_ * 0.45);
				float house = step(0.55, hash(vec2(block_, 3.0))) * (0.10 + 0.13 * hash(vec2(block_, 8.0)));
				vec3 leaves = vec3(0.05, 0.075, 0.03) * (0.25 + 2.0 * smoothstep(0.3, 0.75, fine(vec2(round_ * 4.0, up * 38.0))));
				vec3 wall = mix(vec3(0.42, 0.36, 0.30), vec3(0.55, 0.53, 0.50), hash(vec2(block_, 1.0)));
				sky = mix(sky, wall, smoothstep(house + 0.004, house, up) * step(0.01, house));
				return mix(leaves, sky, smoothstep(trees - 0.004, trees + 0.004, up));
			}`
	}
};

export const PLACE_NAMES = Object.keys(PLACES);

/** `environment` for reflections, a `sun` that can cast shadows, `sky` (a mesh around it all), and the `ground`'s color. */
export function light(T, renderer, name = 'studio', { size = 256 } = {}) {
	const { sun: told, ground, glsl } = PLACES[name];
	const sky = new T.Mesh(
		new T.SphereGeometry(1, 48, 24),
		new T.ShaderMaterial({
			side: T.BackSide,
			depthWrite: false,
			vertexShader: 'varying vec3 way; void main() { way = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
			fragmentShader: `varying vec3 way; ${glsl}
				void main() { gl_FragColor = vec4(radiance(normalize(way)), 1.0);
				#include <tonemapping_fragment>
				#include <colorspace_fragment>
				}`
		})
	);
	sky.scale.setScalar(40);
	const maker = new T.PMREMGenerator(renderer);
	const environment = maker.fromScene(new T.Scene().add(sky), 0, 0.1, 100, { size }).texture;
	maker.dispose();
	sky.removeFromParent();
	const sun = new T.DirectionalLight(told.color, told.strength);
	sun.position.set(...told.from).multiplyScalar(4);
	return { environment, sun, sky, ground };
}
