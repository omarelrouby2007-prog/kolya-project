
import os
import numpy as np  # matrixالمكتبة الخاصه بال 
import matplotlib.pyplot as plt #ده علشان يرسم الشكل
from PIL import Image  #هنا علشان احط  الصورة

IMAGE_PATH = "test_image.png"  #ده اسم الصورة قلي انا منزلها

# ===== غير القيم دي وجرب =====
ANGLE = 60           # rotation: الزاوية بالدرجات (عكس عقارب الساعة)
SX, SY = 1.5, 1.5     # scaling: تكبير في x وتصغير في y
KX, KY = 0.5, 0.5       # shearing: ميل في اتجاه x و y
REFLECT_LINE = "y=-x"  # reflection: "x" أو "y" أو "y=x" أو "y=-x"
FLIP_H, FLIP_V = False, False   # flipping: أفقي (يمين/شمال) ، رأسي (فوق/تحت)

F = np.array([[0, 1, 1, 2.5, 2.5, 1, 1, 3, 3, 0], # هنا 10*2 هتكون موجودة في الصور قلي بعتها
              [0, 0, 2, 2,   3,   3, 4, 4, 5, 5]])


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


# ===== مصفوفات التحويل (كلها 2*2 علشان احنا شغالين 2D) =====
def rotation_matrix(theta_deg):
    t = np.radians(theta_deg)   # numpy بتشتغل بالراديان مش بالدرجات
    return np.array([[np.cos(t), -np.sin(t)],
                     [np.sin(t),  np.cos(t)]])


def scaling_matrix(sx, sy):
    return np.array([[sx, 0],
                     [0, sy]])


def shearing_matrix(kx, ky):
    # x_new = x + kx*y   و   y_new = ky*x + y
    return np.array([[1,  kx],
                     [ky, 1]])


def reflection_matrix(line):
    # انعكاس حوالين خط بيعدي بنقطة الأصل
    matrices = {
        "x":    [[1, 0],  [0, -1]],   # y بتتعكس
        "y":    [[-1, 0], [0, 1]],    # x بتتعكس
        "y=x":  [[0, 1],  [1, 0]],    # x و y بيبدلوا مكان بعض
        "y=-x": [[0, -1], [-1, 0]],   # بيبدلوا مع تغيير الإشارة
    }
    return np.array(matrices[line])


def flipping_matrix(horizontal, vertical):
    # -1 معناها اقلب المحور ده ، 1 معناها سيبه زي ما هو
    fx = -1 if horizontal else 1
    fy = -1 if vertical else 1
    return np.array([[fx, 0],
                     [0, fy]])


def change_colors(A, color=(0, 0, 0)):
    B = A.copy()
    inner = B[15:-15, 15:-15]  # بنسيب إطار 15 بكسل من كل ناحية
    mask = (inner < 30).all(axis=2)  # البكسلات الغامقة بس
    inner[mask] = color
    return B


def plot_F(ax, M, name):#بتاخد المصفوفة Mدي بتاعت ال2ديه وبتضربها في الحرق
    G = M @ F #هنا صربنا الاتنين مع بعد
    ax.fill(F[0], F[1], alpha=0.5, label="original")#الصفر ده الصف بتاع الحرف والواحد ده العمود قبل الضرب في2ديه
    ax.fill(G[0], G[1], alpha=0.5, label="after")#بعد ضرب
    ax.axhline(0, color="black") #horizontal line at y=0 and it`color is balck
    ax.axvline(0, color="black")# vertical line ay x=0 and it`s color is black
    ax.axis("equal")#بيخلّي مقياس x ومقياس y متساويين، يعني 1 على المحور الأفقي بنفس طول 1 على الرأسي. من غيره
    ax.grid(True)#بيرسم شبكة مربعات في الخلفية
    ax.legend()
    ax.set_title("F shape - " + name)# بيكتب فوق الرسمها عنوانها


def transform_image(A, M):#لفانكشن بتاخد صورتك A والمصفوفة M
    h, w = A.shape[:2] #ده بيخلني اخد قمتين من الصورة الطول و العرض
    cx, cy = (w - 1) / 2, (h - 1) / 2     #وهنا انا بحسب النقطة    

    corners = np.array([[-cx, cx, cx, -cx], #فيها الأركان الأربعة للصورة، كل عمود ركن (x, y)، زي F بالظبط. وبما إن المركز بقى (0,0)، الأركا
                        [ cy, cy, -cy, -cy]])
    new = M @ corners #بنطبّق M على الأركان الأربعة بس، مش على ملايين البكسلات.
    xmin, xmax = new[0].min(), new[0].max() #بيجيبوا أصغر وأكبر قيمة، فنعرف الصورة الجديدة بتمتد من فين لفين
    ymin, ymax = new[1].min(), new[1].max()
    # round علشان خطأ الكسور الصغير جدا (زي cos 90) ميزودش بكسل أسود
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
    B = transform_image(A, M)#الصورة يعد التعديل
    ax_before.imshow(A)
    ax_before.set_title("Original")
    ax_after.imshow(B)
    ax_after.set_title("After " + name)
    # سايبين المحاور ظاهرة علشان الفرق في المقاس يبان (مهم في scaling)


if __name__ == "__main__":
    transformations = {
        "Rotation":   rotation_matrix(ANGLE),
        "Scaling":    scaling_matrix(SX, SY),
        "Shearing":   shearing_matrix(KX, KY),
        "Reflection": reflection_matrix(REFLECT_LINE),
        "Flipping":   flipping_matrix(FLIP_H, FLIP_V),
    }

    if not os.path.exists(IMAGE_PATH):  # لو مفيش صورة، ارسم صورة الاختبار
        make_test_image(IMAGE_PATH)
    A = load_image(IMAGE_PATH)
    A = change_colors(A, (0, 255, 0))

    # صف لكل تحويل ، و3 أعمدة: حرف F ، الصورة الأصلية ، الصورة بعد التحويل
    fig, axes = plt.subplots(len(transformations), 3, figsize=(12, 18),
                             layout="constrained")

    for row, (name, M) in zip(axes, transformations.items()):
        det = np.linalg.det(M)
        print("\n" + name)
        print("M =\n", M)
        print("det =", round(det, 3))
        plot_F(row[0], M, name)
        if np.isclose(det, 0):
            print("det = 0 -> no inverse, image skipped")
            row[1].axis("off")
            row[2].axis("off")
            continue
        plot_image(row[1], row[2], A, M, name)

    fig.savefig("results.png", dpi=100)  # بيحفظ كل النتايج في صورة واحدة
    fig.set_size_inches(12, 8.5)         # مقاس أصغر علشان النافذة تدخل في الشاشة
    plt.show()
