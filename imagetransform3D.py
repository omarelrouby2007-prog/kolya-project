import os
import numpy as np  # matrixالمكتبة الخاصه بال 
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection        #ده علشان يرسم الشكل
from PIL import Image  #هنا علشان احط  الصورة
IMAGE_PATH = "test_image.png" #ده اسم الصورة قلي انا منزلها

# ===== غير القيم دي وجرب =====
ANGLE_X = 45   # لفة حوالين محور x بالدرجات
ANGLE_Y = 45  # لفة حوالين محور y بالدرجات
ANGLE_Z = 45  # لفة حوالين محور z، وهي نفس لفة الـ 2D
SX, SY, SZ = 1.5, 0.5, 2      # scaling في التلات اتجاهات
KXY, KXZ = 0.5, 0             # shearing: x بتميل مع y ومع z
KYX, KYZ = 0, 0               # y بتميل مع x ومع z
KZX, KZY = 0.5, 0             # z بتميل مع x ومع y
REFLECT_PLANE = "yz"          # reflection: "xy" أو "xz" أو "yz"
FLIP_X, FLIP_Y, FLIP_Z = False, True, True  # flipping: انهي محور يتقلب

F = np.array([[0, 1, 1, 2.5, 2.5, 1, 1, 3, 3, 0], # هنا بقت 10*3، الصف التالت هو z وكله صفر يعني الحرف مسطح
              [0, 0, 2, 2,   3,   3, 4, 4, 5, 5],
              [0, 0, 0, 0,   0,   0, 0, 0, 0, 0]])
def make_test_image(path):
    # بترسم صورة اختبار: خلفية رمادي وحرف F أسود ومربع أحمر في الركن
    A = np.full((100, 160, 3), 90, dtype=np.uint8)
    A[20:80, 40:55] = 0       # العمود بتاع الحرف
    A[20:32, 40:110] = 0      # الشرطة اللي فوق
    A[45:57, 40:90] = 0       # الشرطة اللي في النص
    A[:10, :10] = (255, 0, 0) # المربع الأحمر علشان نعرف الركن راح فين
    Image.fromarray(A).save(path)


def load_image(path):#الدالة دي بتاخد الpath الصورة
    A = np.array(Image.open(path).convert("RGB"))#بيفتح ملف الصورةوبيحولها لمصفوفةوصورةبالالوان من غيره الصورة هتكون ابيض واسود
    print("Image shape (h, w, channels):", A.shape)#بيطبع ارتفاع وعرض الصورة
    print("Pixel [20, 20] =", A[20, 20])#دي المفروض انت حاتها علشان RGB[90,90,90]
    return A


def rotation_x(theta_deg):  # بتلف حوالين x، فالصف والعمود بتوع x ما بيتغيروش
    t = np.radians(theta_deg)   # numpy بتشتغل بالراديان مش بالدرجات
    return np.array([[1, 0,          0],
                     [0, np.cos(t), -np.sin(t)],
                     [0, np.sin(t),  np.cos(t)]])


def rotation_y(theta_deg):  # بتلف حوالين y، فالصف والعمود بتوع y ما بيتغيروش
    t = np.radians(theta_deg)
    return np.array([[ np.cos(t), 0, np.sin(t)],
                     [ 0,         1, 0],
                     [-np.sin(t), 0, np.cos(t)]])


def rotation_z(theta_deg):  # نفس مصفوفة الـ 2D، بس زودنا صف وعمود لـ z
    t = np.radians(theta_deg)
    return np.array([[np.cos(t), -np.sin(t), 0],
                     [np.sin(t),  np.cos(t), 0],
                     [0,          0,         1]])


def rotation_matrix(ax_deg, ay_deg, az_deg):
    # بيتقري من اليمين: بنلف حوالين x وبعدين y وبعدين z
    return rotation_z(az_deg) @ rotation_y(ay_deg) @ rotation_x(ax_deg)


def scaling_matrix(sx, sy, sz):
    return np.array([[sx, 0,  0],
                     [0,  sy, 0],
                     [0,  0,  sz]])


def shearing_matrix(kxy, kxz, kyx, kyz, kzx, kzy):
    # x_new = x + kxy*y + kxz*z   ونفس الفكرة لـ y و z
    return np.array([[1,   kxy, kxz],
                     [kyx, 1,   kyz],
                     [kzx, kzy, 1]])


def reflection_matrix(plane):
    # في 3D الانعكاس بيكون حوالين مستوى، والمحور العمودي عليه هو اللي إشارته بتتعكس
    matrices = {
        "xy": [[1, 0, 0],  [0, 1, 0],  [0, 0, -1]],  # z بتتعكس
        "xz": [[1, 0, 0],  [0, -1, 0], [0, 0, 1]],   # y بتتعكس
        "yz": [[-1, 0, 0], [0, 1, 0],  [0, 0, 1]],   # x بتتعكس
    }
    return np.array(matrices[plane])


def flipping_matrix(flip_x, flip_y, flip_z):
    # -1 معناها اقلب المحور ده ، 1 معناها سيبه زي ما هو
    fx = -1 if flip_x else 1
    fy = -1 if flip_y else 1
    fz = -1 if flip_z else 1
    return np.array([[fx, 0,  0],
                     [0,  fy, 0],
                     [0,  0,  fz]])



def change_colors(A, color=(0, 255, 0)):
    B = A.copy()
    inner = B[15:-15, 15:-15]
    mask = (inner < 30).all(axis=2)
    inner[mask] = color
    return B




def plot_F(ax, M, name):#بتاخد المصفوفة Mدي بتاعت ال3ديه وبتضربها في الحرف
    G = M @ F #هنا صربنا الاتنين مع بعد
    ax.add_collection3d(Poly3DCollection([list(zip(*F))], alpha=0.5, facecolor="blue", label="original"))   # original
    ax.add_collection3d(Poly3DCollection([list(zip(*G))], alpha=0.5, facecolor="orange", label="after")) # after#الصف الاول x والتاني y والتالت z قبل الضرب في 3ديه
    #بعد ضرب
    m = max(np.abs(F).max(), np.abs(G).max()) # أكبر قيمة علشان نساوي المقياس في المحاور التلاتة
    ax.set_xlim(-m, m)#بيخلّي مقياس x وy وz متساويين، يعني 1 على اي محور بنفس الطول. من غيره
    ax.set_ylim(-m, m)
    ax.set_zlim(-m, m)
    ax.set_box_aspect((1, 1, 1)) # بيخلي الصندوق مكعب
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_zlabel("z")
    ax.view_init(elev=60, azim=-70) # زاوية الرؤية، علشان الحرف ميبانش على حرفه
    ax.set_title("F shape - " + name)# بيكتب فوق الرسمها عنوانها

def transform_image(A, M):#لفانكشن بتاخد صورتك A والمصفوفة M
    M = M[:2, :2] # الجديد: الصورة 2D، فبناخد الجزء 2*2 بس من M
    h, w = A.shape[:2] #ده بيخلني اخد قمتين من الصورة الطول و العرض
    cx, cy = (w - 1) / 2, (h - 1) / 2     #وهنا انا بحسب النقطة    

    corners = np.array([[-cx, cx, cx, -cx], #فيها الأركان الأربعة للصورة، كل عمود ركن (x, y)، زي F بالظبط. وبما إن المركز بقى (0,0)، الأركا
                        [ cy, cy, -cy, -cy]])
    new = M @ corners #بنطبّق M على الأركان الأربعة بس، مش على ملايين البكسلات.
    xmin, xmax = new[0].min(), new[0].max() #بيجيبوا أصغر وأكبر قيمة، فنعرف الصورة الجديدة بتمتد من فين لفين
    ymin, ymax = new[1].min(), new[1].max()
    W = int(np.floor(round(xmax - xmin, 6))) + 1#هما عرض وارتفاع الصورة الجديدة
    H = int(np.floor(round(ymax - ymin, 6))) + 1
    cols, rows = np.meshgrid(np.arange(W), np.arange(H)) 

 #np.arange(W) بيعمل الأرقام 0، 1، 2، ... لحد W-1.
 #np.meshgrid بيعمل شبكة: cols فيها رقم العمود لكل بكسل، وrows فيها رقم الصف.
 #cols + xmin بيحوّل رقم العمود لإحداثي x في المحاور اللي المركز فيها هو الأصل. فالعمود 0 هو أقصى
#ymax - rows نفس الفكرة لـ y، بس مقلوبة، لأن الصفوف بتزيد لتحت لكن y الرياضي بيزيد لفوق
#.ravel() بيفرد المصفوفة في صف واحد طويل.
#np.vstack بيرصّ الصفين فوق بعض، فتطلع P بشكل 2×(عدد البكسلات). وده نفس شكل F، كل عمود
    P = np.vstack([(cols + xmin).ravel(), (ymax - rows).ravel()])
    S = np.linalg.inv(M) @ P
    src_col = np.rint(S[0] + cx).astype(int)
    src_row = np.rint(cy - S[1]).astype(int)
    valid = (src_col >= 0) & (src_col < w) & (src_row >= 0) & (src_row < h)
    #np.linalg.inv(M) هو M⁻¹ اللي خدته في الكلاس
    #S = M⁻¹ @ P: لكل بكسل جديد (P) بنضربه في الـ inverse، فيطلع مكانه في الصورة الأصلية. ولو M
    #ملهاش inverse (det = 0) السطر ده هو اللي بيرمي Singular matrix
    #+ cx وcy - بيرجّعوا الإحداثيات من "المركز هو الأصل" لأرقام صف وعمود الصورة العادية
    out = np.zeros((H, W) + A.shape[2:], dtype=A.dtype)
    flat = out.reshape(-1, *A.shape[2:])
    flat[valid] = A[src_row[valid], src_col[valid]]
    return out


def plot_image(ax_before, ax_after, A, M, name):#الصورة القديمة
    ax_before.imshow(A)
    ax_before.set_title("Original")
    ax_after.set_title("After " + name)
    # الصورة مسطحة (z = 0) فبنعرض ظلها على مستوى xy ، يعني الجزء 2*2 من M
    if abs(np.linalg.det(M[:2, :2])) < 1e-6:  # الصورة بقت واقفة على حرفها
        ax_after.text(0.5, 0.5, "seen edge-on (no 2D inverse)",
                      ha="center", va="center", transform=ax_after.transAxes)
        ax_after.axis("off")
        return
    ax_after.imshow(transform_image(A, M))#الصورة يعد التعديل


if __name__ == "__main__":
    transformations = {
        "Rotation":   rotation_matrix(ANGLE_X, ANGLE_Y, ANGLE_Z),
        "Scaling":    scaling_matrix(SX, SY, SZ),
        "Shearing":   shearing_matrix(KXY, KXZ, KYX, KYZ, KZX, KZY),
        "Reflection": reflection_matrix(REFLECT_PLANE),
        "Flipping":   flipping_matrix(FLIP_X, FLIP_Y, FLIP_Z),
    }

    if not os.path.exists(IMAGE_PATH):  # لو مفيش صورة، ارسم صورة الاختبار
        make_test_image(IMAGE_PATH)
    A = load_image(IMAGE_PATH)
    A = change_colors(A, (0, 255, 0))

    # عمود لكل تحويل ، و3 صفوف: حرف F في 3D ، الصورة الأصلية ، الصورة بعد التحويل
    fig = plt.figure(figsize=(20, 12), layout="constrained")
    grid = fig.add_gridspec(3, 5, height_ratios=[1.6, 1, 1]) # صف الـ 3D أكبر شوية

    for i, (name, M) in enumerate(transformations.items()):
        print("\n" + name)
        print("M =\n", np.round(M, 3))
        print("det =", round(np.linalg.det(M), 3))
        ax_F = fig.add_subplot(grid[0, i], projection="3d") # محاور 3D
        ax_before = fig.add_subplot(grid[1, i])
        ax_after = fig.add_subplot(grid[2, i])
        plot_F(ax_F, M, name)
        plot_image(ax_before, ax_after, A, M, name)

    # مفتاح ألوان واحد للرسمة كلها
    handles, labels = ax_F.get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside upper center", ncols=2)

    fig.savefig("results_3d.png", dpi=100)  # بيحفظ كل النتايج في صورة واحدة
    fig.set_size_inches(15, 8.5)            # مقاس أصغر علشان النافذة تدخل في الشاشة
    plt.show()