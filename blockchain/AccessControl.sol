
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract AccessControl {

    address public contractOwner;

    uint256 public totalAssets;

    struct Asset {
        uint256 assetId;
        address owner;
        string assetReference;
        bool exists;
    }

    struct Permission {
        bool canView;
        bool canDownload;
        bool canEdit;
        bool active;
        uint256 grantedAt;
    }

    struct AssetActivity {
        uint256 assetId;
        address performedBy;
        string activity;
        uint256 timestamp;
    }

    mapping(uint256 => Asset) public assets;

    mapping(
        uint256 => mapping(address => Permission)
    ) public permissions;

    mapping(
        uint256 => AssetActivity[]
    ) private assetActivities;

    event AssetRegistered(
        uint256 indexed assetId,
        address indexed owner,
        string assetReference
    );

    event PermissionGranted(
        uint256 indexed assetId,
        address indexed user,
        bool canView,
        bool canDownload,
        bool canEdit
    );

    event PermissionRevoked(
        uint256 indexed assetId,
        address indexed user
    );

    event AssetActivityRecorded(
        uint256 indexed assetId,
        address indexed performedBy,
        string activity,
        uint256 timestamp
    );

    modifier onlyAssetOwner(uint256 assetId) {

        require(
            assets[assetId].exists,
            "Asset does not exist"
        );

        require(
            assets[assetId].owner == msg.sender,
            "Only asset owner can perform this action"
        );

        _;
    }

    constructor() {

        contractOwner = msg.sender;
    }

    // Register a digital asset
    function registerAsset(
        uint256 assetId,
        string memory assetReference
    ) external {

        require(
            assetId > 0,
            "Invalid asset ID"
        );

        require(
            !assets[assetId].exists,
            "Asset already registered"
        );

        require(
            bytes(assetReference).length > 0 &&
            bytes(assetReference).length <= 200,
            "Invalid asset reference"
        );

        assets[assetId] = Asset({
            assetId: assetId,
            owner: msg.sender,
            assetReference: assetReference,
            exists: true
        });

        totalAssets++;

        emit AssetRegistered(
            assetId,
            msg.sender,
            assetReference
        );
    }

    // Grant asset permissions
    function grantPermission(
        uint256 assetId,
        address user,
        bool canView,
        bool canDownload,
        bool canEdit
    )
        external
        onlyAssetOwner(assetId)
    {

        require(
            user != address(0),
            "Invalid user address"
        );

        require(
            user != msg.sender,
            "Owner already has full access"
        );

        require(
            canView || canDownload || canEdit,
            "At least one permission is required"
        );

        permissions[assetId][user] = Permission({
            canView: canView,
            canDownload: canDownload,
            canEdit: canEdit,
            active: true,
            grantedAt: block.timestamp
        });

        emit PermissionGranted(
            assetId,
            user,
            canView,
            canDownload,
            canEdit
        );
    }

    // Revoke permissions
    function revokePermission(
        uint256 assetId,
        address user
    )
        external
        onlyAssetOwner(assetId)
    {

        require(
            permissions[assetId][user].active,
            "Permission is not active"
        );

        permissions[assetId][user].active = false;

        emit PermissionRevoked(
            assetId,
            user
        );
    }

    // Verify viewing permission
    function canViewAsset(
        uint256 assetId,
        address user
    ) external view returns (bool) {

        require(
            assets[assetId].exists,
            "Asset does not exist"
        );

        if (assets[assetId].owner == user) {
            return true;
        }

        Permission memory permission =
            permissions[assetId][user];

        return permission.active && permission.canView;
    }

    // Verify download permission
    function canDownloadAsset(
        uint256 assetId,
        address user
    ) external view returns (bool) {

        require(
            assets[assetId].exists,
            "Asset does not exist"
        );

        if (assets[assetId].owner == user) {
            return true;
        }

        Permission memory permission =
            permissions[assetId][user];

        return permission.active && permission.canDownload;
    }

    // Verify editing permission
    function canEditAsset(
        uint256 assetId,
        address user
    ) external view returns (bool) {

        require(
            assets[assetId].exists,
            "Asset does not exist"
        );

        if (assets[assetId].owner == user) {
            return true;
        }

        Permission memory permission =
            permissions[assetId][user];

        return permission.active && permission.canEdit;
    }

    // Record asset activity
    function recordActivity(
        uint256 assetId,
        string memory activity
    ) external {

        require(
            assets[assetId].exists,
            "Asset does not exist"
        );

        require(
            assets[assetId].owner == msg.sender ||
            permissions[assetId][msg.sender].active,
            "Access denied"
        );

        require(
            bytes(activity).length > 0 &&
            bytes(activity).length <= 200,
            "Invalid activity description"
        );

        assetActivities[assetId].push(
            AssetActivity({
                assetId: assetId,
                performedBy: msg.sender,
                activity: activity,
                timestamp: block.timestamp
            })
        );

        emit AssetActivityRecorded(
            assetId,
            msg.sender,
            activity,
            block.timestamp
        );
    }

    // Get activity count
    function getActivityCount(
        uint256 assetId
    ) external view returns (uint256) {

        require(
            assets[assetId].exists,
            "Asset does not exist"
        );

        return assetActivities[assetId].length;
    }

    // Get a specific activity
    function getActivity(
        uint256 assetId,
        uint256 index
    ) external view returns (
        uint256,
        address,
        string memory,
        uint256
    ) {

        require(
            assets[assetId].exists,
            "Asset does not exist"
        );

        require(
            index < assetActivities[assetId].length,
            "Invalid activity index"
        );

        AssetActivity memory activity =
            assetActivities[assetId][index];

        return (
            activity.assetId,
            activity.performedBy,
            activity.activity,
            activity.timestamp
        );
    }

    // Get permission information
    function getPermission(
        uint256 assetId,
        address user
    ) external view returns (
        bool,
        bool,
        bool,
        bool,
        uint256
    ) {

        require(
            assets[assetId].exists,
            "Asset does not exist"
        );

        Permission memory permission =
            permissions[assetId][user];

        return (
            permission.canView,
            permission.canDownload,
            permission.canEdit,
            permission.active,
            permission.grantedAt
        );
    }

    // Get asset owner
    function getAssetOwner(
        uint256 assetId
    ) external view returns (address) {

        require(
            assets[assetId].exists,
            "Asset does not exist"
        );

        return assets[assetId].owner;
    }
}
