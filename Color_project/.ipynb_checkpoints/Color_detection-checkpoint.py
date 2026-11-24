#!/usr/bin/env python
# coding: utf-8

# In[1]:


import pandas as pd
import random
import numpy as np
import cv2

import torch
import matplotlib.pyplot as plt
from botorch.models import SingleTaskGP
from botorch.fit import fit_gpytorch_mll
from botorch.acquisition import qLogExpectedImprovement, LogExpectedImprovement, UpperConfidenceBound, PosteriorMean
from botorch.optim import optimize_acqf
from gpytorch.mlls import ExactMarginalLogLikelihood


# In[2]:


target = pd.read_csv("Target.csv", skipinitialspace=True)


# In[3]:


plt.imshow([target.to_numpy()])


# In[4]:


batch_number = input("Introduce batch number: ")


data = pd.read_csv("Batch"+batch_number+".csv", skipinitialspace=True)
batch_size = 1
data


# In[5]:


def capture_image_from_webcam(output_path="captured_image.jpg", camera_index=0):
    """
    Displays live webcam video. Press Enter to capture and save an image.

    Parameters:
        output_path (str): Path where the captured image will be saved.
        camera_index (int): Index of the webcam (0 is usually the default camera).
    """
    crop_ratio = 0.2
    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        print("❌ Could not open webcam.")
        return

    print("📷 Press ENTER to capture image. Press ESC to quit without saving.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("⚠️ Failed to grab frame.")
            break


        h, w, _ = frame.shape

        # Compute the size of the central crop
        crop_w = int(w * crop_ratio)
        crop_h = int(h * crop_ratio)

        # Compute top-left corner of the crop
        x1 = w // 2 - crop_w // 2
        y1 = h // 2 - crop_h // 2
        x2 = x1 + crop_w
        y2 = y1 + crop_h

        # Crop the central region
        cropped = frame[y1:y2, x1:x2]
        cv2.imshow("Webcam - Press ENTER to capture", cropped)

        key = cv2.waitKey(1)
        if key == 13:  # Enter key
            cv2.imwrite(output_path, cropped)
            print(f"✅ Image saved to {output_path}")
            break
        elif key == 27:  # ESC key
            print("🚪 Exiting without saving.")
            break

    cap.release()
    cv2.destroyAllWindows()

    rgb_frame = cv2.cvtColor(cropped, cv2.COLOR_BGR2RGB)

    return rgb_frame


# In[7]:


for i in range(batch_size):
    index = data[(data.Batch == int(batch_number)) & (data.Sample == i)].index[0]

    frame = capture_image_from_webcam("photo_batch_"+batch_number+"_"+str(i)+".jpg")
    #frame = cv2.cvtColor(cv2.imread("photo_batch_"+batch_number+"_"+str(i)+".jpg"), cv2.COLOR_BGR2RGB)

    mean_rgb = frame.mean(axis=(0, 1)) / 255


    print(f"Mean RGB value: {mean_rgb}")

    color = np.array([[mean_rgb]])

    # Show the color
    plt.imshow(color)
    plt.axis('off')  # Hide axes
    plt.show()

    data.iloc[index, data.columns.get_loc('R')] = mean_rgb[0]
    data.iloc[index, data.columns.get_loc('G')] = mean_rgb[1]
    data.iloc[index, data.columns.get_loc('B')] = mean_rgb[2]

    distance = -np.linalg.norm(color[0] - target)
    data.iloc[index, data.columns.get_loc('Distance')] = distance


# In[8]:


cols = ['W', 'C', 'M', 'Y', 'K']
dim = len(cols)
bounds = torch.stack([torch.zeros(dim), torch.ones(dim)])

train_x = torch.tensor(data[cols].to_numpy()).to(dtype=torch.float64)
train_y = torch.tensor(data['Distance'].to_numpy())
train_y = train_y.unsqueeze(-1)


# In[9]:


# Fit GP model
gp = SingleTaskGP(train_x, train_y)
mll = ExactMarginalLogLikelihood(gp.likelihood, gp)
fit_gpytorch_mll(mll)

"""
# Acquisition function
EI = qLogExpectedImprovement(model=gp, best_f=train_y.max())

# Optimize acquisition to get a batch of 5 new candidates
candidate_batch, _ = optimize_acqf(
    acq_function=EI,
    bounds=bounds,
    q=batch_size,
    num_restarts=10,
    raw_samples=200,
)
"""
PostMean = PosteriorMean(gp)
candidate_batch, _ = optimize_acqf(
    acq_function=PostMean,
    bounds=bounds,
    q=1,
    num_restarts=10,
    raw_samples=200,
)

candidate_batch


# In[10]:


new_data = pd.DataFrame(candidate_batch.numpy(), columns=['W', 'C', 'M', 'Y', 'K'])
new_data['Batch'] = int(batch_number) + 1
new_data['Sample'] = np.arange(batch_size)


# In[11]:


for col in data.columns:
    if col not in new_data.columns:
        new_data[col] = np.nan
new_data


# In[12]:


data = pd.concat([data, new_data], ignore_index=True)
data.to_csv("Batch"+str(int(batch_number)+1)+".csv", index=False)

C = candidate_batch.numpy()
C_norm = C / C.sum(axis=1, keepdims=True)
compositions = pd.DataFrame(C_norm[:,1:]*0.1, columns=['C', 'M', 'Y', 'K'])
compositions['W'] = 1-np.sum(C_norm[:,1:], axis = 1)*0.1

compositions = compositions.round(2)
compositions.to_csv('compositions.csv', index=False)
