// A software studio turntable for SolidCraft OBJ exports. All mesh positions
// and smooth normals come from CAD. Orthographic coordinates have Z toward
// the camera, Y up. We retain a G-buffer for bevel highlights and occlusion.
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;

struct V {
    float x = 0, y = 0, z = 0;
    V operator+(V o) const { return {x + o.x, y + o.y, z + o.z}; }
    V operator-(V o) const { return {x - o.x, y - o.y, z - o.z}; }
    V operator*(float s) const { return {x * s, y * s, z * s}; }
    float dot(V o) const { return x * o.x + y * o.y + z * o.z; }
    float len() const { return sqrtf(dot(*this)); }
    V unit() const { return *this * (1 / max(.0001f, len())); }
    V cross(V b) const { return {y * b.z - z * b.y, z * b.x - x * b.z, x * b.y - y * b.x}; }
};
enum class Finish { metal, rubber, nylon, copper, coating };
struct Triangle {
    int v[3], n[3];
    V color;
    Finish finish;
};
struct Pixel {
    float z = -1e7;
    V n, c, p;
    Finish finish;
};
float rad(float a) { return a * .01745329252f; }
float sq(float a) { return a * a; }
float sat(float a) { return clamp(a, 0.f, 1.f); }
float hash01(unsigned x) {
    x ^= x >> 16;
    x *= 0x7feb352d;
    x ^= x >> 15;
    x *= 0x846ca68b;
    x ^= x >> 16;
    return float(x) * (1 / 4294967296.f);
}
float grain(float t) { return hash01(unsigned(int(t * 11.f))) - .5f; }

// SolidCraft exports triangles with absolute vertex//normal indices.
// Reject other OBJ layouts instead of silently dropping faces.
struct Mesh {
    vector<V> points{V{}};
    vector<V> normals{V{}};
    vector<Triangle> triangles;
};
Mesh readMesh(const string &file) {
    Mesh mesh;
    ifstream in(file + ".obj"), mtl(file + ".mtl");
    map<string, V> palette;
    string cmd, mat;
    while (mtl >> cmd) {
        if (cmd == "newmtl")
            mtl >> mat;
        if (cmd == "Kd") {
            V &c = palette[mat];
            mtl >> c.x >> c.y >> c.z;
        }
    }
    V color = {.68, .72, .76};
    Finish finish = Finish::metal;
    string line;
    while (getline(in, line)) {
        if (line.starts_with("v ") || line.starts_with("vn ")) {
            V p;
            const char *first = line.c_str() + (line[1] == 'n' ? 3 : 2);
            if (sscanf(first, "%f%f%f", &p.x, &p.y, &p.z) != 3 || !isfinite(p.len()))
                throw runtime_error("Invalid OBJ vector");
            (line[1] == 'n' ? mesh.normals : mesh.points).push_back(p);
        } else if (line.starts_with("usemtl ")) {
            const auto name = line.substr(7);
            color = palette.at(name);
            finish = name == "O_ring" || name == "Sealing_lip" || name == "Rubber_foot" ||
                     name == "Rubber_core" || name == "Polyurethane_pad" || name == "Bond_layer" ||
                     name == "Fan_gasket" || name == "Grommet" ? Finish::rubber :
                     name == "Tube_plug" || name == "Sleeve_cap" || name == "Profile_cap" ||
                     name == "Grip" || name == "Impeller" || name == "Shroud" || name == "Board" ||
                     name == "Shoulder_washer" || name == "Lens" || name == "Clip" ||
                     name == "Plunger" || name == "P_clip" || name == "Tie_mount" ? Finish::nylon :
                     name == "Crush_washer" ? Finish::copper :
                     name == "Steel_case" ? Finish::coating : Finish::metal;
        } else if (line.starts_with("f ")) {
            Triangle t;
            if (sscanf(line.c_str() + 2, "%d//%d %d//%d %d//%d", &t.v[0], &t.n[0], &t.v[1], &t.n[1],
                       &t.v[2], &t.n[2]) != 6)
                throw runtime_error("Invalid OBJ face");
            for (int i = 0; i < 3; i++) {
                if (t.v[i] < 1 || t.n[i] < 1 || t.v[i] >= int(mesh.points.size()) ||
                    t.n[i] >= int(mesh.normals.size()))
                    throw runtime_error("Invalid OBJ face index");
            }
            t.color = color;
            t.finish = finish;
            mesh.triangles.push_back(t);
        }
    }
    if (mesh.triangles.empty())
        throw runtime_error("No triangles in " + file + ".obj");
    return mesh;
}

// Rasterize depth and interpolated attributes before evaluating any light.
vector<Pixel> rasterize(const Mesh &mesh, int size, V X, V Y, V view) {
    auto project = [&](V p) { return V{p.dot(X), p.dot(Y), p.dot(view)}; };
    V lo = {1e6, 1e6, 1e6}, hi = lo * -1;

    vector<V> vertices(1), normals(1);
    const auto &world = mesh.points;
    for (size_t i = 1; i < world.size(); i++) {
        V q = project(world[i]);
        vertices.push_back(q);
        lo = {min(lo.x, q.x), min(lo.y, q.y), min(lo.z, q.z)};
        hi = {max(hi.x, q.x), max(hi.y, q.y), max(hi.z, q.z)};
    }
    for (size_t i = 1; i < mesh.normals.size(); i++)
        normals.push_back(project(mesh.normals[i]));
    if (max(hi.x - lo.x, hi.y - lo.y) < .00001f)
        throw runtime_error("Empty projection");
    V center = (lo + hi) * .5f;
    float scale = size * .91f / max(hi.x - lo.x, hi.y - lo.y);
    auto screen = [&](V v) { return (v - center) * scale + V{size * .5f, size * .5f, 0}; };
    vector<Pixel> g(size * size);
    for (auto t : mesh.triangles) {
        V a = screen(vertices[t.v[0]]), b = screen(vertices[t.v[1]]), c = screen(vertices[t.v[2]]);
        V B = b - a, C = c - a;
        float det = B.x * C.y - C.x * B.y;
        if (abs(det) < 1.e-7f)
            continue;
        int x0 = min({a.x, b.x, c.x}), x1 = max({a.x, b.x, c.x});
        int y0 = min({a.y, b.y, c.y}), y1 = max({a.y, b.y, c.y});
        for (int y = y0; y <= y1; y++)
            for (int x = x0; x <= x1; x++) {
                float dx = x + .5f - a.x, dy = y + .5f - a.y;
                float v = (dx * C.y - C.x * dy) / det, w = (B.x * dy - dx * B.y) / det,
                      u = 1 - v - w;
                if (min({u, v, w}) < -.00002f)
                    continue;
                float z = a.z + v * B.z + w * C.z;
                Pixel &p = g[y * size + x];
                if (z < p.z)
                    continue;
                V n = normals[t.n[0]] * u + normals[t.n[1]] * v + normals[t.n[2]] * w;
                V pos = world[t.v[0]] * u + world[t.v[1]] * v + world[t.v[2]] * w;
                p = {z, n.unit(), t.color, pos, t.finish};
            }
    }
    return g;
}

vector<unsigned char> shade(const vector<Pixel> &g, int size, V zAxis) {
    // Horizon-based ambient occlusion from several screen-space directions.
    vector<unsigned char> image(size * size * 4);
    for (int y = 1; y < size - 1; y++)
        for (int x = 1; x < size - 1; x++) {
            int index = y * size + x;
            Pixel p = g[index];
            if (p.z < -1e6)
                continue;
            V n = p.n, sum = n * 1.8f;
            float rim = 0, occlusion = 0;
            for (int i = 0; i < 10; i++) {
                float angle = i * .62831853f + hash01(index) * .6f;
                float cs = cosf(angle), sn = sinf(angle);
                float horizon = 0;
                for (float d = 1.f; d < size * .23f; d *= 1.96f) {
                    int dx = roundf(cs * d), dy = roundf(sn * d);
                    if (x + dx < 0 || y + dy < 0 || x + dx >= size || y + dy >= size)
                        break;
                    const Pixel &q = g[index + dy * size + dx];
                    float dz = q.z - p.z;
                    if (d == 1) {
                        if (abs(dz) < 3)
                            sum = sum + q.n * .42f;
                        if (dz < -3)
                            rim += .13f;
                    }
                    if (q.z < -1e6)
                        continue;
                    V delta = {float(dx), float(dy), dz};
                    float dist = delta.len();
                    float cosine = (n.dot(delta) - .2f) / dist;
                    horizon = max(horizon, cosine * sat(1 - dist / (size * .34f)));
                }
                occlusion += horizon * .1f;
            }
            n = sum.unit();
            float ao = expf(-2.27f * occlusion);
            float U = float(x) / size - .5f, W = float(y) / size - .5f;
            V eye = V{-.17f * U, -.17f * W, 1}.unit();
            V reflection = n * (2 * n.dot(eye)) - eye;
            // A set of luminous panels and dark flags in a neutral photo studio.
            float a = atan2f(reflection.x, reflection.z);
            float h = reflection.y + .24f * W - .11f * U;
            auto box = [](float t, float width) { return expf(-sq(t / width)); };
            float stripe =
                .32f + .28f * cosf(3 * a + .8f) + .20f * cosf(5 * a + .7f) + .08f * cosf(9 * a);
            float sideLight = .15f + max(.0f, stripe) * .86f + .42f * box(a + 1.68f, .29f) +
                              .6f * box(a - 2.52f, .27f);
            float broad = .59f - .20f * U + .24f * W + .30f * box(U + W * .6f + .24f, .205f) -
                          .20f * box(U + W * .6f - .13f, .14f);
            float top = sat((n.dot(zAxis) - .79f) * 6.f);
            float value = sideLight * (1 - top) + broad * top;
            value += .24f * box(h - .73f, .24f) + .12f * box(h + .88f, .22f);
            // Highly polished metals reflect a tighter softbox pattern.
            if (p.c.x > .85f && p.c.z > .87f) {
                value = .23f + .9f * box(h - .55f, .28f) + .52f * box(h + .57f, .26f) +
                        .5f * box(reflection.x - .25f, .17f) * box(h, .45f);
                ao = sqrtf(ao);
            }
            value += .23f * powf(1 - sat(n.z), 4) + rim * .50f;
            // Concentric turning marks on horizontal faces, axial bands on sides.
            float r = hypotf(p.p.x, p.p.y);
            float tex = grain(r) * top + grain(p.p.z) * (1 - top);
            value *= 1 + .061f * tex + .034f * (hash01(index) - .5f);
            value = clamp(value * ao, .043f, 1.31f);
            // Preserve the finish family (brass, anodized, stainless or dark steel).
            V col = p.c;
            if (p.finish == Finish::copper)
                col = {1.16, .71, .5};
            else if (col.x > col.z * 1.2f)
                col = {1.04, .75, .39};
            else if (col.z > col.x * 1.6f)
                col = {.27, .48, .73};
            else
                col = col * (col.x < .42f ? 1.75f : 1.37f);
            float shine = sat((value - .70f) * 1.15f) * ao;
            // Polymer faces diffuse the light without the turned-metal bands.
            if (p.finish == Finish::rubber || p.finish == Finish::nylon || p.finish == Finish::coating) {
                const float diffuse = n.dot(V{-.48f, .72f, .5f});
                value = (.68f + .36f * diffuse) * ao;
                col = p.c;
                shine = (.21f * box(h - .52f, .36f) + .16f * powf(1 - sat(n.z), 3)) * ao;
                if (p.finish == Finish::nylon) shine *= .48f;
            }
            auto channel = [&](float c) {
                float output = value * c + shine * (1 - c) * .65f;
                if (output > .91f)
                    output = .91f + .09f * (1 - expf((.91f - output) * 10));
                return (unsigned char)(sat(output) * 255 + .5f);
            };
            int k = ((size - 1 - y) * size + x) * 4;
            image[k] = channel(col.x);
            image[k + 1] = channel(col.y);
            image[k + 2] = channel(col.z);
            image[k + 3] = 255;
        }
    return image;
}

int main(int argc, char **argv) try {
    if (argc != 7)
        throw runtime_error("Usage: studio OBJ_STEM AZIMUTH ELEVATION ROLL SIZE OUTPUT_RGBA");
    float az = rad(atof(argv[2])), el = rad(atof(argv[3])), roll = rad(atof(argv[4]));
    int size = atoi(argv[5]);
    V view = {cosf(az) * cosf(el), sinf(az) * cosf(el), sinf(el)};
    V side = {-sinf(az), cosf(az), 0}, up = view.cross(side);
    V X = side * cosf(roll) + up * sinf(roll), Y = view.cross(X);

    if (size < 64 || size > 4096 || !isfinite(X.len()) || !isfinite(Y.len()))
        throw runtime_error("Invalid camera settings");
    auto mesh = readMesh(argv[1]);
    auto buffer = rasterize(mesh, size, X, Y, view);
    auto image = shade(buffer, size, {X.z, Y.z, view.z});
    ofstream out(argv[6], ios::binary);
    out.write((char *)image.data(), image.size());
    out.close();
    if (!out)
        throw runtime_error("Could not save render");
    return 0;
} catch (const exception &e) {
    fprintf(stderr, "%s\n", e.what());
    return 1;
}
