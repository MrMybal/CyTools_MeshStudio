"""Direct OpenGL preview of the degree-zero 3DGS PLY exported by Idol."""
import numpy as np


def read_idol(path):
    if path.suffix.lower() != '.ply':
        return None
    with path.open('rb') as stream:
        if stream.readline(64).strip() != b'ply' or stream.readline(64).strip() != b'format binary_little_endian 1.0':
            return None
        count, fields = 0, []
        for _ in range(64):
            line = stream.readline(512).strip()
            if line == b'end_header':
                break
            if line.startswith(b'element vertex '):
                count = int(line.split()[-1])
            elif line.startswith(b'property float '):
                fields.append(line.split()[-1])
            elif not line.startswith(b'comment '):
                return None
        else:
            return None
        if fields != (b'x y z nx ny nz f_dc_0 f_dc_1 f_dc_2 opacity scale_0 scale_1 scale_2 '
                      b'rot_0 rot_1 rot_2 rot_3').split():
            return None
        if not 0 < count <= 1048576 or path.stat().st_size != stream.tell() + count * 68:
            raise ValueError('Unexpected Gaussian PLY length.')
        rows = np.fromfile(stream, dtype='<f4', count=count * 17).reshape(count, 17)
    if not np.isfinite(rows).all():
        raise ValueError('Invalid Gaussian attributes.')
    return rows


# Project the three oriented Gaussian axes with the derivative of the perspective
# divide. A Cholesky factor of their 2D covariance maps a unit disc to the ellipse.
VERTEX = """#version 330
uniform mat4 mvp;
uniform vec2 viewport;
in vec3 center;
in vec4 color;
in vec3 sigma;
in vec4 quat;
out vec4 rgba;
out vec2 local;
vec3 rotate(vec3 v) {
    vec4 q = normalize(quat);
    return v + 2.0 * cross(q.yzw, cross(q.yzw, v) + q.x * v);
}
vec2 project_axis(vec3 v, vec4 clip) {
    vec4 d = mvp * vec4(rotate(v), 0.0);
    return 0.5 * viewport * (d.xy - d.w * clip.xy / clip.w) / clip.w;
}
void main() {
    vec4 clip = mvp * vec4(center, 1.0);
    rgba = color;
    local = vec2((gl_VertexID & 1) == 0 ? -3. : 3., gl_VertexID < 2 ? -3. : 3.);
    if (clip.w <= 0. || color.a < 0.0039) {
        gl_Position = vec4(2.,2.,2.,1.);
        return;
    }
    vec2 a = project_axis(vec3(sigma.x,0,0), clip);
    vec2 b = project_axis(vec3(0,sigma.y,0), clip);
    vec2 c = project_axis(vec3(0,0,sigma.z), clip);
    vec3 x = vec3(a.x,b.x,c.x), y = vec3(a.y,b.y,c.y);
    float l = sqrt(dot(x,x) + 0.3);
    float m = dot(x,y) / l;
    float n = sqrt(max(dot(y,y) + 0.3 - m*m, 0.001));
    clip.xy += 2.0 * clip.w * (mat2(l,m,0.,n) * local) / viewport;
    gl_Position = clip;
}
"""
FRAGMENT = """#version 330
in vec4 rgba;
in vec2 local;
out vec4 pixel;
uniform float gain;
void main() {
    float a = rgba.a * exp(-0.5 * dot(local, local));
    if (a < 0.0039 || dot(local, local) > 9.) discard;
    pixel = vec4(rgba.rgb * gain, a);
}
"""


class SplatPreview:
    def __init__(self, ctx, rows, origin, radius):
        self.program = ctx.program(vertex_shader=VERTEX, fragment_shader=FRAGMENT)
        self.data = np.empty((len(rows), 14), dtype='f4')
        self.data[:, :3] = (rows[:, :3] - origin) / radius
        self.data[:, 3:6] = np.clip(.5 + .2820947918 * rows[:, 6:9], 0, 1)
        self.data[:, 6] = 1 / (1 + np.exp(-np.clip(rows[:, 9], -40, 40)))
        self.data[:, 7:10] = np.exp(np.clip(rows[:, 10:13], -24, 8)) / radius
        self.data[:, 10:] = rows[:, 13:]
        self.buffer = ctx.buffer(reserve=self.data.nbytes, dynamic=True)
        self.vao = ctx.vertex_array(self.program, [
            (self.buffer, '3f 4f 3f 4f /i', 'center', 'color', 'sigma', 'quat')])
        self.direction = None

    def draw(self, matrix, width, height, exposure):
        import moderngl
        mvp = np.asarray(matrix, dtype='f4').reshape(4, 4)
        if not np.array_equal(self.direction, mvp[3, :3]):
            self.direction = mvp[3, :3].copy()
            depth = self.data[:, :3] @ self.direction
            self.buffer.write(self.data[np.argsort(-depth)].tobytes())
        self.program['mvp'].write(mvp.T.tobytes())
        self.program['viewport'].value = width, height
        self.program['gain'].value = 2 ** exposure
        self.vao.render(moderngl.TRIANGLE_STRIP, vertices=4, instances=len(self.data))
